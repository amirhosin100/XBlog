from django.contrib.messages import success
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy

app_name = "blog"

urlpatterns = [

    path("",views.main_page,name="main"),
    path("ticket/",views.ticket,name="ticket"),
    path("opinion/",views.opinion,name="opinion"),
    path("posts/",views.PostListView.as_view(),name="post_list"),
    path("posts/<pk>/",views.PostDetailView.as_view(),name="post_detail"),
    path("posts/<pk>/comment",views.comment_view,name="comment"),
    path("create-post/",views.create_post,name="create_post"),
    path("delete-post/<post_id>",views.delete_post,name="delete_post"),
    path("delete-iamge/<post_id>/<image_id>",views.delete_iamge,name="delete_iamge"),
    path("edit-post/<post_id>",views.edit_post,name="edit_post"),
    path("scerch-post/",views.scerch_post,name="scerch-post"),

    path("profile/",views.profile,name="profile"),
    path("profile/blogs",views.profile_blogs,name="profile_blogs"),
    path("profile/edit",views.edit_account,name="edit_account"),

    path("login/" , auth_views.LoginView.as_view(),name="login"),
    path("logout/" , auth_views.LogoutView.as_view(),name="logout"),

    path("password-change/",auth_views.PasswordChangeView.as_view(success_url=reverse_lazy("blog:change_password_done"),template_name='registration/password_change_form.html'),name="change_password"),
    path("password-change/done/",auth_views.PasswordChangeDoneView.as_view(),name="change_password_done"),

    path("password-reset/",auth_views.PasswordResetView.as_view(success_url="done"),name="password_reset"),
    path("password-reset/done/",auth_views.PasswordResetDoneView.as_view(),name="password_reset_done"),
    path("password-reset-confirm/<uidb64>/<token>",auth_views.PasswordResetConfirmView.as_view(success_url=reverse_lazy("blog:password_reset_complete")),name="password_reset_confirm"),
    path("password-reset/complete",auth_views.PasswordResetCompleteView.as_view(),name="password_reset_complete"),

    path("register/",views.register,name="register"),

    path("show-comment",views.show_comment,name="show_comment"),
    path("profile-persone/<user_id>/",views.profile_persone,name="profile_persone"),

]