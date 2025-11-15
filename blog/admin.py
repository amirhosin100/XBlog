from django.contrib import admin
from django_jalali.admin.filters import JDateFieldListFilter
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

# Register your models here.
from .models import *

class CommentInline(admin.StackedInline):
    model = Comment
    extra = 0

class ImageInline(admin.StackedInline):
    model = Image
    extra = 0

class AccountInline(admin.StackedInline):
    model = AccountModel
    can_delete = False

admin.site.unregister(User)

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = [AccountInline]


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title","author","publish","status"]
    list_filter = ["status",("publish",JDateFieldListFilter)]
    raw_id_fields = ("author",)
    date_hierarchy = "publish"
    prepopulated_fields = {"slug":["title"]}
    list_editable = ["status"]
    inlines = [CommentInline,ImageInline]

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ["first_name","last_name","subject","create"]

@admin.register(Opinion)
class OpinionAdmin(admin.ModelAdmin):
    list_display = ["first_name","last_name","age"]
    search_fields = ["first_name","last_name"]

@admin.register(Comment)
class OpinionAdmin(admin.ModelAdmin):
    list_display = ["post","first_name","last_name","email","status"]
    search_fields = ["first_name","last_name","message"]
    list_filter = [("created",JDateFieldListFilter),("update",JDateFieldListFilter),"status"]
    list_editable = ["status"]

@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ["post","title","description","created"]
    list_filter = [("created",JDateFieldListFilter)]
    search_fields = ["title","description"]

@admin.register(AccountModel)
class AccountAdmin(admin.ModelAdmin):
    list_display = ["user","bio","birthday","job","photo"]
    search_fields = ["user"]
    list_filter = [("birthday",JDateFieldListFilter)]