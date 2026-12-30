param([string]$Revision='v007')
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$rows=Import-Csv -LiteralPath "$PSScriptRoot/takes/$Revision/k6001/swords.csv" -Encoding utf8
$mat=[Drawing.Bitmap]::new(1960,800)
$g=[Drawing.Graphics]::FromImage($mat)
$g.SmoothingMode=[Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
function Get-PlotColor ($value) { [Drawing.ColorTranslator]::FromHtml($value) }
function Write-PlotText ($words, $sz, $x, $y, $color, $bold=$false, $align=$false) {
   $font=[Drawing.Font]::new("Microsoft YaHei UI",[single]$sz,[Drawing.FontStyle]([int]$bold),[Drawing.GraphicsUnit]::Pixel)
   $brush=[Drawing.SolidBrush]::new((Get-PlotColor $color))
   $fmt=[Drawing.StringFormat]::new()
   if($align){$fmt.Alignment='Center';$fmt.LineAlignment='Center'}
   $g.DrawString([string]$words,$font,$brush,[single]$x,[single]$y,$fmt)
   $fmt.Dispose();$brush.Dispose();$font.Dispose()
}
$g.Clear((Get-PlotColor '#0B1828'))
$shine='#E4F3F6'; $warm='#E8BC78'; $cyan='#8FE4DE'; $muted='#ABC0D2'
Write-PlotText '御剑术   /   二十剑从哪里收回来' 39 56 30 $shine $true
Write-PlotText '剑尖的地面投影     +X 向右   ·   +Z 向上     |     坐标来自 Unity 排演' 22 1200 44 $muted
$sep=[Drawing.Pen]::new((Get-PlotColor '#2F4C67'),2)
$minor=[Drawing.Pen]::new((Get-PlotColor '#1D3146'),1.5)
$g.DrawLine($sep,60,110,1898,110)
foreach($i in 0,1){
  $frame=@(533,572)[$i]; $c=@($warm,$cyan)[$i]
  $x=60+945*$i
  $cx=$x+445; $cy=441
  $scale=@(146,330)[$i]
  $spacing=@(1,.5)[$i]
  $tick=[single]($scale*$spacing)
  $letter=@('U533   立剑已齐','U572   全阵向中心收束')[$i]
  $span=@('横跨 5.012 米','横跨 2.187 米')[$i]
  Write-PlotText $letter 28 $x 136 $c $true
  Write-PlotText $span 24 ($x+692) 141 $muted
  for($m=-2;$m -le 2;$m++){
    $a=$cx+$tick*$m
    $pen=if($m -eq 0){$sep}else{$minor}
    $g.DrawLine($pen,[single]$a,199,[single]$a,680)
    Write-PlotText ([string]($m*$spacing)) 19 $a 701 $muted $false $true
  }
  for($m=-1;$m -le 1;$m++){
    $b=$cy-$tick*$m
    $pen=if($m -eq 0){$sep}else{$minor}
    $g.DrawLine($pen,$x,[single]$b,($x+890),[single]$b)
    Write-PlotText ([string]($m*$spacing)) 19 ($x+16) ($b-17) $muted $false $true
  }
  $points=@($rows|Where-Object {[int]$_.frame -eq $frame})
  if($points.Count -ne 20 -or (@($points | Select-Object -ExpandProperty blade -Unique)).Count -ne 20){throw "剑数变化"}
  $paint=[Drawing.SolidBrush]::new((Get-PlotColor $c))
  foreach($point in $points){
     $px=[single]($cx+[double]$point.tipX*$scale)
     $py=[single]($cy-[double]$point.tipZ*$scale)
     $g.FillEllipse($paint,[single]($px-17),[single]($py-17),34,34)
     Write-PlotText ('{0:d2}' -f (1+[int]$point.blade)) 18 $px ($py-0.5) '#0B1828' $true $true
  }
  $paint.Dispose()
}
$g.DrawLine($sep,60,729,1898,729)
Write-PlotText '同号为同一剑。左右两图分别按 1 米、0.5 米画格，读收束幅度请看坐标。图中仅示排演位置，原作景深无法精确量取。' 22 57 746 $muted
$mat.Save("$PSScriptRoot/work/swordplan129.png",[Drawing.Imaging.ImageFormat]::Png)
$minor.Dispose();$sep.Dispose();$g.Dispose();$mat.Dispose()
