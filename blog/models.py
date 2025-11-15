from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.urls import reverse
from django_jalali.db import models as jmodels
from django_resized import ResizedImageField
from django.db.models.signals import post_delete
from django.dispatch import receiver

# Create your models here.
class ManagerPost(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status="PB")

class Post(models.Model):
    title = models.CharField(max_length=200 ,verbose_name="عنوان")
    description = models.TextField(verbose_name="توضیحات")
    author = models.ForeignKey(User,on_delete=models.CASCADE,related_name="user_post",verbose_name="نویسنده")
    slug = models.SlugField(verbose_name="اسلاگ")
    reading_time = models.PositiveIntegerField(verbose_name="زمان مطالعه")

    class Status(models.TextChoices):
        DRAFT = "DA" ,"Draft"
        PUBLISHED = "PB" , "Published"
        REJECTED = "RJ", "Rejected"

    class Category(models.TextChoices):
        TECH =  "تکنولوژی" ,"تکنولوژی"
        PROGRAMMING =  "برنامه-نویسی" ,"برنامه نویسی"
        AI =  "هوش-مصنوعی" ,"هوش مصنوعی"
        GAME =  "بازی" ,"بازی"
        OTHER = "دیگر" ,"دیگر"

    status = models.CharField(max_length=2,choices=Status.choices,default=Status.DRAFT,verbose_name="وضعیت")
    category = models.CharField(choices=Category.choices,default=Category.OTHER,verbose_name="دسته بندی")

    publish = jmodels.jDateTimeField(default=timezone.now,verbose_name="تاریخ انتشار")
    created = jmodels.jDateTimeField(auto_now_add=True)
    update = jmodels.jDateTimeField(auto_now=True)


    objects = jmodels.jManager()
    published = ManagerPost()

    class Meta:
        ordering = [
            "-publish"
        ]
        indexes = [
            models.Index(fields=["-publish"])
        ]
        verbose_name = "پست"
        verbose_name_plural = "پست ها"
    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("blog:post_detail",args=[self.id])

class Ticket(models.Model):
    class Subject(models.TextChoices):
        OPINION = "OP" ,"نظر"
        OFFER = "OR" ,'پیشناد'
        CRITICICM = "CR","انتقاد"

    first_name = models.CharField(max_length=100, verbose_name="نام")
    last_name = models.CharField(max_length=100, verbose_name="نام خانوادگی")
    message = models.TextField(verbose_name="پیام")
    email = models.EmailField(verbose_name="ایمیل")
    telphone = models.CharField(max_length=11, verbose_name="شماره تلفن")
    subject = models.CharField(max_length=2,choices=Subject.choices, verbose_name="موضوع")

    create = jmodels.jDateTimeField(auto_now_add=True,verbose_name="زمان ارسال")

    objects = jmodels.jManager()

    def __str__(self):
        return self.first_name

    class Meta:
        ordering = [
            "-create"
        ]
        indexes = [
            models.Index(fields=["-create"])
        ]
        verbose_name = "تیکت"
        verbose_name_plural = "تیکت ها"

class Opinion(models.Model):
    first_name = models.CharField(max_length=100,verbose_name="نام")
    last_name = models.CharField(max_length=100,verbose_name="نام خانوادگی")
    age = models.CharField(max_length=2,verbose_name="سن")
    message = models.TextField(verbose_name="نظر")
    create = jmodels.jDateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "نظرسنجی"
        verbose_name_plural = "نظرسنجی ها"

class Comment(models.Model):
    post = models.ForeignKey(Post,on_delete=models.CASCADE,related_name="comment_post",verbose_name="پست")
    first_name = models.CharField(max_length=100, verbose_name="نام")
    last_name = models.CharField(max_length=100, verbose_name="نام خانوادگی")
    email = models.EmailField(verbose_name="ایمیل")
    message = models.TextField(verbose_name="پیام")

    status = models.BooleanField(default=False,verbose_name="وضعیت")

    created = jmodels.jDateTimeField(auto_now_add=True,verbose_name="زمان ایجاد")
    update = jmodels.jDateTimeField(auto_now=True,verbose_name="زمان بروزرسانی")

    objects = jmodels.jManager()

    class Meta:
        ordering = [
            "-created"
        ]
        indexes = [
            models.Index(fields=[
                "-created"
            ])
        ]
        verbose_name = "کامنت"
        verbose_name_plural = "کامنت ها"

    def __str__(self):
        return  f"{self.first_name} برای پست : {self.post.title}"

class Image(models.Model):
    post = models.ForeignKey(Post,models.CASCADE,related_name="images",verbose_name="پست")
    image = ResizedImageField(upload_to="posts_images/%Y/%m",verbose_name="تصویر",size=[1920,1080],crop=["middle","center"],quality=100)
    title = models.CharField(max_length=100,verbose_name="عنوان",null=True,blank=True)
    description = models.TextField(max_length=250,verbose_name="توضیحات",null=True,blank=True)
    created = jmodels.jDateTimeField(auto_now_add=True,verbose_name="تاریخ ایجاد")

    class Meta :
        ordering = [
            "-created"
        ]
        indexes = [
            models.Index(fields=[
                "-created"
            ])
        ]
        verbose_name = "تصویر"
        verbose_name_plural = "تصویر ها"

    def __str__(self):
        name = ''
        if self.title :
            name = self.title
        else:
            num = self.image.name.split("/")[-1].split(".")
            num.pop(-1)
            for i in range(1,len(num),2):
                num.insert(i,".")
            for item in num :
                name += item
        return name

class AccountModel(models.Model):
    user = models.OneToOneField(User,models.CASCADE,verbose_name="کاربر",related_name="account")
    birthday = jmodels.jDateField(verbose_name="تاریخ تولد",blank=True,null=True)
    bio = models.TextField(max_length=250,verbose_name="بیوگرافی",blank=True,null=True)
    photo = ResizedImageField(upload_to="account_images",size=[500,500],quality=70,crop=["middle","center"],blank=True,null=True)
    job = models.CharField(max_length=100,verbose_name="شغل",blank=True,null=True)

    def __str__(self):
        return self.user.username
    class Meta :
        verbose_name = "اکانت"
        verbose_name_plural = "اکانت ها"

@receiver(post_delete, sender=Image)
def delete_image(sender, instance,**kwargs):
    if instance.image :
        instance.image.delete(False)

