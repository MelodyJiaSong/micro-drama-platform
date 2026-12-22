from finals6 import *
rd=b/'recut'
def srcs():
 return {r['key'].split('_')[0]:r for sc in read(pp)['content']['scenes'][6:16]for g in sc['groups'] for r in g['refs']if r['kind']=='image'}
if __name__=='__main__':
 print(pp,cc,nav,rd)
 print([i for i in read(nav)['sceneCuts'] if '7-s16'in i['id'] or i.get('part')=='ep02'].__str__()[:680])
 refs=srcs()
 print(len(refs),list(refs))
 getmodel(rd)
 print('model ok')
 print(panel([(k,root/refs[k]['path'])for k in ('bg33','bg21','bg39','bg45','bg9','bg41','p21','bg43','bg26')],rd/'preview_',345,194,3,9))
