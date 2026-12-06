from django import template

register = template.Library()


@register.inclusion_tag("snippets/stars.html")
def stars(rating: int):
    return {"stars": "".join("★" for _ in range(rating))}
