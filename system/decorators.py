from django.http import HttpResponseForbidden

def role_required(allowed_roles):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            role = request.user.userprofile.role
            if role not in allowed_roles:
                return HttpResponseForbidden("Not allowed")
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
