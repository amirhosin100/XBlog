from django import template

register = template.Library()

@register.filter()
def filter_image(text:str,images_url:list):
    list_des = text.split("{تصویر}")
    num = 1
    images_url = [image.image.url for image in images_url]
    if len(images_url) >= 1 :
        images_url.pop(0)
    for url in images_url :
        list_des.insert(num,url)
        num += 2
    return  list_des

@register.filter()
def is_image(text):
    if "/media" in text:
        return True
    else:
        return False
