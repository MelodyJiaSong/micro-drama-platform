Add-Type -AssemblyName System.Drawing
function Show-SurveySheet($name,$files,$w,$cols){
$h=[int]($w*.625);$b=[Drawing.Bitmap]::new($w*$cols,($h+16)*[math]::Ceiling($files.Count/$cols));$gr=[Drawing.Graphics]::FromImage($b);$font=[Drawing.Font]::new('Arial',10)
$i=0;foreach ($file in $files){
$im=[Drawing.Image]::FromFile((Resolve-Path $file).Path);$x=$i%$cols*$w;$y=[int][math]::Floor($i/$cols)*($h+16);$gr.DrawImage($im,[int]$x,[int]$y,$w,$h);$gr.DrawString([io.path]::GetFileNameWithoutExtension($file),$font,[Drawing.Brushes]::White,$x,($y+$h));$im.Dispose();$i++}
$b.Save((Resolve-Path $z).Path+'/'+$name+'.jpg',[Drawing.Imaging.ImageFormat]::Jpeg);$gr.Dispose();$b.Dispose()
}
Show-SurveySheet 'field' @((Get-ChildItem $stage/field685 -Filter '*_0.png').FullName) 104 13
Show-SurveySheet 'old' @((Get-ChildItem $stage/*/*_wide.png |Sort-Object Name).FullName) 119 10
