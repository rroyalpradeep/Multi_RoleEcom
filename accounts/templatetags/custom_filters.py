from django import template
register = template.Library()

@register.filter
def sum_values(items, key):
    try:
        return sum(getattr(x, key, 0) if not isinstance(x, dict) else x.get(key, 0) for x in items)
    except Exception:
        return 0
