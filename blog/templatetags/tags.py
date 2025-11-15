from django import template
from django.db.models import Count
from ..models import Post
from django.contrib.auth.models import User
from django.db.models import  Count,Max,Min

register = template.Library()


@register.simple_tag()
def lasted_post(num=3,id=None):
    if id :
        posts = Post.published.all().exclude(id=id)[:num]
        print(True)
    else :
        posts = Post.published.all()[:num]
    return posts

@register.simple_tag()
def count_comment(post):
    comment = post.comment_post.all().filter(status=True).count()
    return  comment

@register.simple_tag()
def user_best(num=2) :
    users = User.objects.annotate(count_post=Count("user_post")).order_by("-count_post")[:num]
    return users

@register.filter()
def count_post(user):
    users = User.objects.annotate(count_post=Count("user_post"))
    user = users.get(id=user.id)
    return user.count_post

EN_TO_FA = {
    '0': '۰',
    '1': '۱',
    '2': '۲',
    '3': '۳',
    '4': '۴',
    '5': '۵',
    '6': '۶',
    '7': '۷',
    '8': '۸',
    '9': '۹',
}

@register.filter(name="fa")
def to_persian_numbers(value):
    return ''.join(EN_TO_FA.get(ch, ch) for ch in str(value))

@register.simple_tag()
def max_time_post() :
    return Post.published.aggregate(time_max =Max("reading_time"))["time_max"]

@register.simple_tag()
def min_time_post() :
    return Post.published.aggregate(time_min =Min("reading_time"))["time_min"]

@register.inclusion_tag("all/line.html")
def make_line(url:str,height:int) :
    context = {
        "image" : url,
        "height" : height
    }
    return context