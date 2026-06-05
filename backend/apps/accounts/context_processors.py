def user_profile(request):
    profile = None
    if request.user.is_authenticated:
        try:
            profile = request.user.profile
        except Exception:
            pass
    return {'user_profile': profile}
