from code import *
edit(ui/'lib/continuity.ts',('  preview?:{snapshot','  environmentPreview?:{snapshot'),('book.preview={snapshot','book.environmentPreview={snapshot'))
p=ui/'components/ProductionCards.tsx'
p.write_text(p.read_text('utf8').replace('book.preview?.time','book.environmentPreview?.time').replace('book.preview?.snapshot','book.environmentPreview?.snapshot').replace('book.preview&&env','book.environmentPreview&&env').replace('book.preview.time','book.environmentPreview.time'),'utf8')

