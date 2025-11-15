from django.shortcuts import render,redirect,get_object_or_404
from .models import *
from django.core.paginator import Paginator,EmptyPage,PageNotAnInteger
from django.views.generic import ListView,DetailView
from .forms import *
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils.text import slugify
from django.contrib.postgres.search import TrigramSimilarity
from django.contrib import messages
from  django.contrib.auth import authenticate ,login
from django.http import HttpResponseForbidden
from django.contrib.auth.views import PasswordResetView
#Create decorator for checking user

def check_user_post(user,post_id):
    post = get_object_or_404(Post,id=post_id)
    if post.author == user :
        return True
    else:
        return False

# Create your views here.
def main_page(request):
    return render(request,"main_page/index.html")

def postview(request):
    return render(request, "main_page/index.html")

class PostListView(ListView):
    posts = None
    paginate_by = 9
    template_name = "list/index.html"
    context_object_name = "posts"

    def get_queryset(self):
        query = self.request.GET.get("category",False)
        if query :
            self.posts = Post.published.filter(category=query)
        else:
            self.posts = Post.published.all()
        return self.posts

    def get_context_data(self, **kwargs):

        list_row = []
        for i in range(0, len(self.posts), 3):
            mylist = self.posts[i:i + 3]
            list_row.append(mylist)
        # row in page
        row = self.paginate_by // 3

        page_number = int(self.request.GET.get('page',1)) * row
        context = super().get_context_data(**kwargs)
        context["list"] = list_row[page_number-row:page_number]
        context["int"] = page_number
        return context

class PostDetailView(DetailView):
    queryset = Post.published.all()
    template_name = "detail/detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        pk = self.kwargs["pk"]
        # comments
        post = get_object_or_404(Post,id=pk,status = Post.Status.PUBLISHED)
        comment = post.comment_post.filter(status=True)
        #form
        form = CommentForm()
        # post_end
        posts = Post.published.all().exclude(id=pk)
        posts = posts[:3]

        context["posts"] = posts
        context["comments"] = comment
        context["form"] = form

        return context

@require_POST
def comment_view(request,pk):
    post = get_object_or_404(Post,id=pk,status=Post.Status.PUBLISHED)
    comment = None
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.save()
    context = {
        "post" : post,
        "comment" : comment,
        "form" : form
    }
    return render(request,"form/comment.html",context)

def ticket(request):
    if request.method == "POST":
        form = TicketForm(request.POST)
        print(request.POST)
        if form.is_valid():
            object = Ticket.objects.create()
            cd = form.cleaned_data
            object.first_name = cd["first_name"]
            object.last_name = cd["last_name"]
            object.message = cd["message"]
            object.email = cd["email"]
            object.telphone = cd["telphone"]
            object.subject = cd["subject"]
            print(cd)
            object.save()
            return redirect("blog:main")
    else:
        form = TicketForm()
    return render(request,"form/ticket.html",{"form":form})

def opinion(request):
    if request.method == "POST" :
        form = OpinionForm(request.POST)
        if form.is_valid():
            object = Opinion.objects.create()
            cd = form.cleaned_data
            object.first_name = cd["first_name"]
            object.last_name = cd["last_name"]
            object.age = cd["age"]
            object.message = cd["message"]
            object.save()
            return redirect("blog:main")
    else:
        form = OpinionForm()
    return render(request,"form/opinion.html",{"form":form})

def create_post(request):
    user_login = True
    if request.method == "POST" :
        form = PostForm(request.POST,request.FILES)
        if request.user.is_authenticated :
            if form.is_valid():
                post = form.save(commit=False)
                post.author = request.user
                post.slug = slugify(post.title)
                post.save()
                images = request.FILES.getlist("images")
                for image in  images:
                    Image.objects.create(image=image,post=post)
                return redirect("blog:main")
        else:
            user_login = False
    else:
        form = PostForm()

    context = {
        "userlogin":user_login ,
        "form" : form
    }

    return render(request,"form/post.html",context)

def scerch_post(request):
    resulte = []
    query = ""
    if "query" in request.GET :
        form = SerechForm(request.GET)
        if form.is_valid():
            query = form.cleaned_data["query"]

            resulte1 = Post.published.annotate(similarity=TrigramSimilarity("title",query))
            resulte1 = resulte1.filter(similarity__gt = 0.1)
            resulte2 = Post.published.annotate(similarity=TrigramSimilarity("description", query))
            resulte2 = resulte2.filter(similarity__gt=0.1)

            resulte3 = Image.objects.annotate(similarity=TrigramSimilarity("title", query))
            resulte3 = resulte3.filter(similarity__gt=0.1)
            resulte4 = Image.objects.annotate(similarity=TrigramSimilarity("description", query))
            resulte4 = resulte3.filter(similarity__gt=0.1)

            resulte_image = list((resulte3 | resulte4).order_by("-similarity"))
            resulte_img = [image.post for image in resulte_image]

            resulte_post = list((resulte1 | resulte2 ).order_by("-similarity"))

            resulte = resulte_img + resulte_post

    context = {
        "resulte" : resulte,
        "query" : query,
    }
    return render(request,"form/serech.html",context)

@login_required
def profile(request) :
    context = {
        "user":request.user
    }
    return render(request, "profile/profile.html",context)

def delete_post(request,post_id):
    if check_user_post(request.user,post_id) :
        post = get_object_or_404(Post ,id=post_id)
        if request.method == "POST":
            post.delete()
            messages.success(request,f"پست ({post.title}) با موفقیت حذف شد")
            return redirect("blog:profile")

        context = {
            "post" :post,
        }

        return render(request, "profile/profile.html", context)
    else:
        return HttpResponseForbidden()

def edit_post(request,post_id):
    if check_user_post(request.user,post_id) :
        user_login = True
        post = get_object_or_404(Post,id=post_id)
        if request.method == "POST":
            form = PostForm(request.POST, request.FILES,instance=post)
            if request.user.is_authenticated:
                if form.is_valid():
                    post = form.save(commit=False)
                    post.author = request.user
                    post.slug = slugify(post.title)
                    post.status = "DA"
                    post.save()
                    images = request.FILES.getlist("images")
                    for image in images:
                        Image.objects.create(image=image, post=post)
                    return redirect("blog:main")
            else:
                user_login = False
        else:
            form = PostForm(instance=post)

        context = {
            "userlogin": user_login,
            "form": form,
            "post":post
        }

        return render(request, "form/post.html", context)
    else:
        return HttpResponseForbidden()

def delete_iamge(request,post_id,image_id):
    if check_user_post(request.user,post_id) :
        image = get_object_or_404(Image,id=image_id)
        image.delete()
        return redirect("blog:edit_post",post_id)
    else:
        return HttpResponseForbidden()

# def user_login(request):
#     error = ""
#     if request.method == "POST":
#         form = LoginForm(request.POST)
#         if form.is_valid():
#             cd = form.cleaned_data
#             user = User.objects.get(username=cd["username"])
#             if user.check_password(cd["password"]) :
#                 if user.is_active :
#                     login(request, user)
#                     return redirect("blog:main")
#                 else:
#                     error = "اکانت شما غیر فعال است"
#             else:
#                 error = "نام کاربری یا رمز عبور اشتباه است."
#
#
#             # user =authenticate(request,username= cd["username"],password=cd["password"])
#             # if user is not None :
#             #     login(request,user)
#             #     return redirect("blog:main")
#             # else:
#             #     error = "نام کاربری یا رمز عبور اشتباه است."
#
#     else:
#         form = LoginForm()
#     context = {
#         "error" : error,
#         "form" :form
#
#     }
#     return render(request, "form/templates/registration/login.html", context)

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = form.save(commit=False)
            user.set_password(cd["password"])
            user.save()
            AccountModel.objects.create(user=user)
            login(request, user)
            return redirect("blog:profile")
    else:
        form = RegisterForm()

    context = {
        "form":form,
    }
    return render(request,"registration/register.html",context)

@login_required
def profile_blogs(request):
    user = request.user
    posts = Post.objects.filter(author=user)
    paginator = Paginator(posts,20)
    page = request.GET.get("page",1)

    try :
        posts = paginator.page(page)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    except PageNotAnInteger :
        posts = paginator.page(1)


    context = {
        "user": user,
        "posts": posts,
    }

    return render(request, "profile/profile_blogs.html", context)

@login_required
def edit_account(request):

    if request.method == "POST":
        user = request.user
        url = user.account.photo
        user_form = UserForm(request.POST,instance=user)
        account_form = AccountForm(request.POST,instance=user.account,files=request.FILES)
        if user_form.is_valid() and account_form.is_valid():
            if request.FILES.getlist("photo") and url:
                print("yes")
            user_form.save()
            account_form.save()
            return redirect("blog:profile")
    else:
        user_form = UserForm(instance=request.user)
        account_form = AccountForm(instance=request.user.account)

    context = {
        "user_form" : user_form,
        "account_form" : account_form,
    }

    return render(request,"form/edit_account.html",context)

@login_required
def show_comment(request):
    posts = Post.published.filter(author=request.user)
    paginator = Paginator(posts,3)
    page = request.GET.get("page",1)
    posts = paginator.page(page)

    return render(request,"profile/show-comments.html",{"posts":posts})

def profile_persone(request,user_id):
    user = get_object_or_404(User,id=user_id)
    posts = Post.published.filter(author=user)
    context = {
        "user":user,
        "posts":posts,
    }
    return render(request,"public/persone.html",context)

