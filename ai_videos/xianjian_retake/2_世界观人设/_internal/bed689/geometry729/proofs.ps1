$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$base=Join-Path (Split-Path -Parent $PSScriptRoot) 'm43/inspection'
$data=@(Get-ChildItem -LiteralPath $base -Recurse -Filter '*.receipt.json' -File | Sort-Object -Property FullName)
$sel=@()
foreach($f in $data){
    $im=$f.FullName.Replace('.receipt.json','.jpg')
    if(-not (Test-Path -LiteralPath $im -PathType Leaf)){continue}
    $meta=Get-Content -LiteralPath $f.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
    if((Get-FileHash -LiteralPath $im -Algorithm SHA256).Hash.ToLowerInvariant() -ne $meta.image){continue}
    $sel+=@([PSCustomObject]@{im=$im;meta=$f.FullName;camera=$meta.camera;project=$meta.project})
}
$w=500
$h=305
for($s=0;$s -lt [Math]::Ceiling($sel.Count / 12);$s++){
    $a=@($sel|Select-Object -Skip ($s*12) -First 12)
    $img=New-Object System.Drawing.Bitmap ($w*3),($h*[Math]::Ceiling($a.Count/3))
    $g=[System.Drawing.Graphics]::FromImage($img)
    $g.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.Clear([System.Drawing.Color]::Black)
    for($i=0;$i -lt $a.Count;$i++){
        $tile=$a[$i]
        $src=[System.Drawing.Image]::FromFile($tile.im)
        $ratio=[Math]::Min(($w-4)/$src.Width,($h-24)/$src.Height)
        $x=[int](($i%3)*$w)
        $y=[int]([Math]::Floor($i/3)*$h)
        $g.DrawImage($src,$x,$y,[int]($src.Width*$ratio),[int]($src.Height*$ratio))
        $g.DrawString($tile.camera,[System.Drawing.SystemFonts]::CaptionFont,[System.Drawing.Brushes]::White,$x,($y+$h-21))
        $src.Dispose()
    }
    $img.Save((Join-Path $PSScriptRoot ("proof_views_"+$s+".jpg")),[System.Drawing.Imaging.ImageFormat]::Jpeg)
    $g.Dispose();$img.Dispose()
}
$sel | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'proof_view_index.json') -Encoding utf8
Write-Output $sel.Count

