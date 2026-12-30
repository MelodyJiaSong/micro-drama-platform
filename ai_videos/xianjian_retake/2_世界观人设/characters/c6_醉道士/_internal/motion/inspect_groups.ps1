param([string]$Revision='fit129c',[string]$Names='a613,a617,a618,a620,a622,a623,a624,k6003,k6005',[string]$Angles='Side,Detail,Contact',[int]$Width=480,[string]$Tag='study',[int]$Cols=3,[int]$Rows=4,[switch]$Art)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$paths=@()
$labels=@()
foreach ($n in ($Names -split ',')) {
    if ($Art){
        $dir=Get-ChildItem -Directory "$PSScriptRoot/../../skills/$($n)_*"|Select-Object -First 1
        $files=Get-ChildItem -File -Path "$($dir.FullName)/ref/film/*/*.png" | Sort-Object FullName
        foreach ($f in $files) {
            $paths+=$f.FullName
            $labels+=("$n  "+$f.Directory.Name+"/"+$f.BaseName)
        }
    } else {
        foreach($angle in ($Angles -split ',')){
            $ext=if ($angle -like 'f0*') {'jpg'} else {'png'}
            $p=Join-Path $PSScriptRoot "takes/$Revision/$n/$angle.$ext"
            if(Test-Path -LiteralPath $p){$paths+=$p;$labels+=("$n  $angle")}
        }
    }
}
$height=[int]($Width*9/16)
$font=New-Object System.Drawing.Font('Consolas',11)
$max=$Cols*$Rows
for ($k=0;$k -lt $paths.Length;$k+=$max) {
    $count=[math]::Min($max,$paths.Length-$k)
    $bmp=New-Object System.Drawing.Bitmap(($Cols*$Width),([int]([math]::Ceiling($count/$Cols)*($height+24))))
    $canvas=[System.Drawing.Graphics]::FromImage($bmp)
    $canvas.Clear([System.Drawing.Color]::FromArgb(17,25,34))
    $canvas.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    for($j=0;$j -lt $count;$j++){
        $im=[System.Drawing.Image]::FromFile($paths[$k+$j])
        $x=[int]($j%$Cols)*$Width
        $y=[int][math]::Floor($j/$Cols)*($height+24)
        $s=[math]::Min($Width/$im.Width,$height/$im.Height)
        $canvas.DrawImage($im,[int]$x,[int]$y,[int]($im.Width*$s),[int]($im.Height*$s))
        $canvas.DrawString($labels[$k+$j],$font,[System.Drawing.Brushes]::Wheat,$x,($y+$height+1))
        $im.Dispose()
    }
    $out=Join-Path $PSScriptRoot "work/$($Tag)_$([int]($k/$max)).jpg"
    $bmp.Save($out,[System.Drawing.Imaging.ImageFormat]::Jpeg)
    $canvas.Dispose()
    $bmp.Dispose()
    Write-Output $out
}
$font.Dispose()
