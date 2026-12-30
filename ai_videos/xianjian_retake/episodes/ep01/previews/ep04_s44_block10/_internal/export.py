exec(compile((__import__('pathlib').Path(__file__).parent/'stage.py').read_text('utf-8-sig').replace('1.26),62','1.24),46').replace('*.65*a','*.91*a').replace('-.38,0,1.24),45','-.53,0,1.24),40').replace('1.59),77','1.62),69').replace('1.46),64','1.50),62'), 'stage.py','exec'))
for ob in sc.objects:
 if ob.type=='MESH' and ob not in fixed:ob.hide_render=True
for ob in fixed:ob.color=(.47,.47,.47,1) if ob.name.startswith(('立柱','供案','造像','朱毯')) else (.74,.74,.74,1)
sh.light='FLAT';sh.show_shadows=False;sh.show_cavity=False
samples=[44,62,99,153,199,262,334,425]
for i,n in enumerate(samples):still(n,'bg%d'%(i+1))
for r,c,h in [(X[0],(.78,.41,.10),1.82),(L[0],(.16,.58,.9),1.62),(G[0],(.44,.14,.58),1.68)]:
 form('站位',(0,0,.74),(.44,.34,1.47),c,.46,r);form('视线',(0,-.045,1.58),(.29,.34,.28),c,'ball',r)
for i,n in enumerate(samples):still(n,'pos%d'%(i+1))
sc.timeline_markers.clear()
for ob in sc.objects:
 if ob.name.startswith(('站位','视线')):ob.hide_render=True
sc.camera=camera((4.7,-10,5.7),(0,.3,1.35),28,'总览')
still(1,'wide')

