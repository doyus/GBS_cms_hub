def user_profile(request):
    if request.user.is_authenticated:
        try:
            profile = request.user.profile
            return {
                'user_profile': profile,
                'user_role_display': profile.get_role_display(),
            }
        except:
            pass
    return {}
