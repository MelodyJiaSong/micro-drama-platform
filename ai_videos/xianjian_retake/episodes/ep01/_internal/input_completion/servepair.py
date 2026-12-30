from code import edit
edit('projects/ai_video_management/apps/api/routes/video_review__route.py',('        pair = env.comparison\n        for name, link', '''        pair = env.comparison
        for link in (pair.blenderProject,pair.unityProject):
            verify_file(review.ROOT,table[link.id])
        scene_assets.validate_dual_files(review.ROOT,table[pair.unityProject.id],pair)
        for name, link'''))

