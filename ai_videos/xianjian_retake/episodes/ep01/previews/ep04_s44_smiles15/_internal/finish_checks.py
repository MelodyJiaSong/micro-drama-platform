from pathlib import Path
p=Path('tools/seedance_schema.py');s=p.read_text('utf8')
s=s.replace('def validate_pair(spec: Prompt, uploads: Uploads):','def validate_uploads(uploads: Uploads):')
i=s.index('    slots = Counter');j=s.index('    for r in refs:\n        counted',i)
a=s[i:j]
s=s[:i]+s[j:]
i=s.index('        if r.slot in ("views"');j=s.index('        expected =',i)
b=s[i:j];s=s[:i]+s[j:]
i=s.index('def validation_report(')
s=s[:i]+"""def validate_pair(spec: Prompt, uploads: Uploads):
    validate_uploads(uploads)
    refs = uploads.inputs
"""+a+'    for r in refs:\n'+b+'\n\n'+s[i:]
s=s.replace('            if spec is None:\n','            if spec is None:\n                validate_uploads(uploads)\n')
p.write_text(s,'utf8')
p=Path('tools/production_checklist.py');s=p.read_text('utf8')
i=s.index("            lines += ['', '## Validation");j=s.index('            for i, label',i)
s=s[:i]+s[j:]
s=s.replace("lines.append(f'| {label} | {result} |')","lines.append(f'| 自动必验 | {label} | {result} |')").replace("            lines += ['', '两项均由程序在出片前重新核验，手动勾选不能替代。']\n","")
p.write_text(s,'utf8')

