from django import template
from markdown import markdown
from markdown import Markdown
from django.utils.safestring import mark_safe
import re

register = template.Library()

@register.filter("markdown")
def mark_text(text):
    return mark_safe(markdown(text))

@register.filter("nomark")
def no_mark(text):
    # حذف نمادهای markdown
    text = re.sub(r'[#*_>`\-~]', '', text)
    # حذف لینک‌ها به فرمت [text](url)
    text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)
    # حذف خط کد
    text = re.sub(r'`{1,3}(.*?)`{1,3}', r'\1', text)
    return text.strip()