# 为正式管理应用的 Markdown 视图预备浏览尺寸，只等比缩放。原图不改动。
param([string]$Source='', [string]$Version='')
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$person=(Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
function New-ReaderSize {
    param([System.IO.FileInfo]$Item, [int]$Width)
    $rel=$Item.FullName.Substring($person.Length+1)
    $output=Join-Path $PSScriptRoot ('web/'+$rel+'.'+$Width+'.jpg')
    if([System.IO.File]::Exists($output) -and [System.IO.File]::GetLastWriteTimeUtc($output) -gt $Item.LastWriteTimeUtc){return}
    $null=[System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($output))
    $image=[System.Drawing.Image]::FromFile($Item.FullName)
    try {
        $scale=[Math]::Min([double]1,[double]$Width/$image.Width)
        if ($Width -ge 800) {$scale=[Math]::Min($scale,690.0/$image.Height)}
        $w=[Math]::Max(1,[int]($image.Width*$scale))
        $h=[Math]::Max(1,[int]($image.Height*$scale))
        $bitmap=New-Object System.Drawing.Bitmap($w,$h)
        $graphics=[System.Drawing.Graphics]::FromImage($bitmap)
        try {
            $graphics.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
            $graphics.PixelOffsetMode=[System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
            $graphics.DrawImage($image,0,0,$w,$h)
            $codec=[System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg' | Select-Object -First 1
            $param=New-Object System.Drawing.Imaging.EncoderParameters(1)
            $param.Param[0]=New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality,[long]94)
            $bitmap.Save($output,$codec,$param)
            $param.Dispose()
        }finally{$graphics.Dispose();$bitmap.Dispose()}
    }finally{$image.Dispose()}
}
$counter=0
foreach($s in 'skills','actions'){
    foreach($dir in (Get-ChildItem -LiteralPath (Join-Path $person $s) -Directory)){
        if($Source -and $dir.Name -notlike "$Source*"){continue}
        if($Version){$root=Join-Path $dir.FullName ('ref/unity/'+$Version)}else{$root=$dir.FullName}
        if(!(Test-Path -LiteralPath $root)){continue}
        foreach($item in (Get-ChildItem -LiteralPath $root -File -Recurse)){
            if($item.Extension -notin '.png','.jpg'){continue}
            $width=884
            if($item.FullName -match '[\\/]ref[\\/]unity[\\/]' -and $item.Name -ne 'analysis.png'){
                $width=216
                if ($item.Name -match '^f[0-9]+\.jpg$'){$width=286}
                if ($item.Name -in 'white.png','Master.png'){New-ReaderSize -Item $item -Width 432}
                if ($item.Name -eq 'Master.png'){New-ReaderSize -Item $item -Width 884}
            }
            New-ReaderSize -Item $item -Width $width
            $counter++
        }
    }
}
Write-Output "$counter full-size assets inspected"
