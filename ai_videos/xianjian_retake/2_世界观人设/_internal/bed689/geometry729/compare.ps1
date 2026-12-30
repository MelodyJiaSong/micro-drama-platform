$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$G=$PSScriptRoot
$B=Split-Path -Parent $G
$res=@()
foreach ($p in @(('selection.json'),('variants.json'))) {
    $obj=Get-Content -Raw -LiteralPath (Join-Path $B "m38/$p") -Encoding utf8 | ConvertFrom-Json
    if($p -eq 'variants.json'){$obj=$obj.yuhang_after}
    foreach ($name in $obj.PSObject.Properties.Name) {
        $item=$name
        if($p -eq 'variants.json'){$item='after_'+$name}
        $arr=@()
        foreach($rel in $obj.$name){
            $leaf=Split-Path -Leaf $rel
            $src=$rel
            if($item -eq 'inn'){$src="photos/inn8/$leaf"; if($leaf -eq 'wide.png'){$src="photos/inn9/$leaf"}}
            if($item -eq 'after_hall' -and $leaf -eq 'plan.png'){$src="photos/hallAfter4/$leaf"}
            if($item -eq 'after_loft' -and $leaf -in 'plan.png','side.png','wide.png'){$src="photos/loftAfter4/$leaf"}
            $arr+=$src
        }
        $res+=@([PSCustomObject]@{item=$item;paths=$arr})
    }
}
$side=490
$h=282
$groups=[math]::Ceiling($res.Count/3)
for($j=0;$j -lt $groups;$j++){
    $set=$res| Select-Object -Skip (3*$j) -First 3
    $target=New-Object System.Drawing.Bitmap ($side*3),($h*2*@($set).Count)
    $gc=[System.Drawing.Graphics]::FromImage($target)
    $gc.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $gc.Clear([System.Drawing.Color]::Black)
    $row=0
    foreach($object in $set){
        $col=0
        foreach($rel in $object.paths){
            $p=Join-Path $B $rel
            if(Test-Path -LiteralPath $p){
                $image=[System.Drawing.Image]::FromFile($p)
                $ratio=[Math]::Min(($h-3)/$image.Height,($side-3)/$image.Width)
                $gc.DrawImage($image,[int](($col%3)*$side),[int]((2*$row+[Math]::Floor($col/3))*$h),[int]($image.Width*$ratio),[int]($image.Height*$ratio))
                $image.Dispose()
            }
            $col+=1
        }
        $gc.DrawString($object.item,[System.Drawing.SystemFonts]::CaptionFont,[System.Drawing.Brushes]::White,($side*2+10),((2*$row+1)*$h+10))
        $row+=1
    }
    $target.Save((Join-Path $G ("review_"+$j+".jpg")),[System.Drawing.Imaging.ImageFormat]::Jpeg)
    $gc.Dispose();$target.Dispose()
}
$res | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $G 'review_index.json') -Encoding UTF8

