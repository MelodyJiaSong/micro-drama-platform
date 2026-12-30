from code import *
p='projects/ai_video_management/apps/api/routes/video_review__route.py'
edit(p,('            complete = (state.status=="current" and not state.gaps() and len(valid)==5','''            spatial=getattr(reg,"_spatial",None)
            space=reg._space_ids[(instance.site,home.area)] if spatial else None
            gaps=spatial.gaps(space,key) if spatial else []
            complete = (state.status=="current" and not state.gaps() and not gaps and len(valid)==5'''),('dict(id=card,deck=home.deck,title=state.title,','dict(id=card,deck=home.deck,title=state.title,space=space,spatialGaps=gaps,'),('        projects[state.instance]=dict(title=building.title,','''        spatial=getattr(reg,"_spatial",None)
        space=reg._space_ids[(building.site,env.area)] if spatial else None
        missing=state.gaps()+(spatial.gaps(space,state.instance) if spatial else [])
        projects[state.instance]=dict(space=space,title=building.title,'''),('layout=layout,missing=state.gaps(),status=state.status,','layout=layout,missing=missing,status=state.status,'))

