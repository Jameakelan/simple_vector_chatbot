from functools import wraps
import inspect


def tool(func_or_name=None):
    """
    A decorator to register a function as a 'tool' with additional metadata.
    If used with an argument, the argument will override the tool name.
    """
    if callable(func_or_name):
        return _register_tool(func_or_name, func_or_name.__name__)
    else:

        # @tool("foo")
        def decorator(func):
            name = func_or_name if func_or_name is not None else func.__name__
            return _register_tool(func, name)
        return decorator


def _register_tool(func, name):
    if func.__doc__ is None:
        raise ValueError("Function must have a docstring")

    func.name = name
    func.description = func.__doc__.strip()

    sig = inspect.signature(func)
    func.args = list(sig.parameters.keys())

    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    wrapper.name = name
    wrapper.description = func.description
    wrapper.args = func.args
    return wrapper
