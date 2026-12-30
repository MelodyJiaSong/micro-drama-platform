from maps import *
def pick(n):
 if n in (66,78,79):
  rel={66:'palace_v3/palacereverse',78:'palace_v2/vow',79:'palace_v2/morning'}[n]
  p=art/'background/xianling'/rel
  return p/(p.name+'.png')
 if n in (60,61):return Path(json.loads((w/'coast.json').read_text('utf8'))[1 if n==60 else 2])
 return plate(n)
if __name__=='__main__':
 selections={sha(pick(k)):'plate' for k in (66,78,79,61,60,59,57,6)}
 selections[sha(person(35))]='identity'
 for k in range(1,53): selections[sha(mapping(k))]='layout'
 path=e/'_internal/reference_use.json';old=path.read_bytes();reg=json.loads(old)
 for h,use in selections.items():
  assert h not in reg['review']
  if use not in reg['allowed'].setdefault(h,[]):reg['allowed'][h].append(use)
 assert path.read_bytes()==old
 save(w/'source_choices.json',selections)
 temp=path.with_suffix('.promise09.tmp');save(temp,reg);temp.replace(path)
