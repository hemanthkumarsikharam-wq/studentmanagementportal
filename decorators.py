from functools import wraps

def log_action(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        print(f"\n[INFO] Executing: {function.__name__}")
        result = function(*args, **kwargs)
        print(f"[INFO] Completed: {function.__name__}")
        return result
    return wrapper