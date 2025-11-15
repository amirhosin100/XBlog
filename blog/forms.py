from django import forms
from django.forms import Textarea
from .models import Comment,Post,AccountModel
from django.contrib.auth.models import User
from django.contrib.auth.views import PasswordResetForm

class TicketForm(forms.Form):
    SUBJECT_CHOICES = (
        ("OP", "نظر"),
        ("OR", 'پیشناد'),
        ("CR", "انتقاد"),
    )

    first_name = forms.CharField(max_length=100,required=True)
    last_name = forms.CharField(max_length=100,required=True)
    message = forms.CharField(widget=Textarea,required=True)
    email = forms.EmailField()
    telphone = forms.CharField(max_length=11,required=True)
    subject = forms.ChoiceField(choices=SUBJECT_CHOICES)

    def clean_telphone(self):
        phone = self.cleaned_data["telphone"]
        if phone :
            if phone.isnumeric():
                return phone
            else:
                raise forms.ValidationError("شماره تلفن عددی نمی باشد")

class OpinionForm(forms.Form):
    first_name = forms.CharField(max_length=100,required=True)
    last_name = forms.CharField(max_length=100,required=True)
    age = forms.CharField(max_length=2,required=True)
    message = forms.CharField(widget=Textarea,required=True)

class CommentForm(forms.ModelForm):
    class Meta :
        model = Comment
        fields = ["first_name","last_name","email","message"]

    def clean_first_name(self):
        first_name = self.cleaned_data["first_name"]
        if first_name :
            if len(first_name) >= 3 :
                return first_name
            else:
                raise forms.ValidationError("نام کوتاه است")

class PostForm(forms.ModelForm):
    class Meta :
        model = Post
        fields = ["title", "description", "reading_time"]

    def clean_title(self):
        title = self.cleaned_data["title"]
        if title :
            if  "بد" in title :
                raise forms.ValidationError("استفاده از کلمات غیر مجاز")
            else:
                return title

    def clean_description(self):
        description = self.cleaned_data["description"]
        number_img = len(self.files.getlist("images"))

        try :
            number_img += len(self.instance.images.all())
        except : pass

        if description :
            list_des = len(description.split("{تصویر}"))
            if len(description) < 50 :
                raise forms.ValidationError("توضیحات خیلی کم است")
            elif (number_img < list_des) and (list_des != 1):
                raise forms.ValidationError("لطفا عکس بیشتری اضافه کنید یا {تصویر} را کم کنید.")
            elif number_img > list_des :
                raise forms.ValidationError("لطفا {تصویر} بیشتری اضافه کنید یا عکس ها را کم کنید.")
            else:
                return description

    def clean(self):
        images = self.files.getlist("images")
        images_post = 0
        if self.instance.id :
            print(self.instance.id)
            post = Post.objects.get(id =self.instance.id)
            images_post = len(post.images.all())

        if images or images_post:
            if len(images) + images_post > 3 :
                raise forms.ValidationError("نباید بیشتر از 3 عکس وارد شود")
        else:
            raise forms.ValidationError("حداقل یک عکس وارد کنید.")

class SerechForm(forms.Form):
    query = forms.CharField(max_length=100)

class LoginForm(forms.Form):
    username = forms.CharField(max_length=250,required=True)
    password = forms.CharField(max_length=250,required=True)

class RegisterForm(forms.ModelForm):
    password = forms.CharField(max_length=30)
    password_repeat = forms.CharField(max_length=30)

    class Meta :
        model = User
        fields = ["first_name","last_name","username","email"]

    def clean_password_repeat(self):
        cd = self.cleaned_data
        if cd["password"] != cd["password_repeat"]:
            raise forms.ValidationError("پسورد ها با هم مطابقت ندارند")
        else:
            return cd["password_repeat"]

    def clean_email(self):
        email = self.cleaned_data["email"]
        users = User.objects.all()
        for user in users :
            if email == user.email :
                raise forms.ValidationError("ایمیل از قبل وجود دارد")
        return email

class UserForm(forms.ModelForm):
    class Meta :
        model = User
        fields = ["first_name","last_name","email"]

class AccountForm(forms.ModelForm):
    class Meta :
        model = AccountModel
        fields = ["birthday","bio","photo","job"]
