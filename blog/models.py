from django.db import models


class Blog(models.Model):
    title = models.CharField(max_length=100, help_text="Title of the blog")
    description = models.TextField(help_text="Description of the blog")
    domain = models.CharField(
        max_length=100, help_text="Domain of the blog", default="www.example.com"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    top_menu_categories = models.ManyToManyField(
        "Category", related_name="top_menu_blogs", blank=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class Author(models.Model):
    name = models.CharField(max_length=100)
    bio = models.TextField()
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name="authors")

    def __str__(self) -> str:
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name="categories")
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="children"
    )

    class Meta:
        # plural name
        verbose_name_plural = "categories"

    def get_descendants(self, include_self=False):
        descendants = []
        if include_self:
            descendants.append(self)
        for child in self.children.all():
            descendants += child.get_descendants(include_self=True)
        return descendants

    def __str__(self) -> str:
        return self.name


class Media(models.Model):
    name = models.CharField(max_length=100)
    file = models.FileField(upload_to="media/", max_length=1000)
    alt_text = models.CharField(max_length=1000, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    blog = models.ForeignKey(
        Blog, on_delete=models.CASCADE, related_name="media", default=None
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.name


class MediaAltSize(models.Model):
    media = models.ForeignKey(Media, on_delete=models.CASCADE, related_name="alt_sizes")
    file = models.FileField(upload_to="media/", max_length=1000)
    alt_text = models.CharField(max_length=1000, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    size = models.CharField(max_length=100)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.media.name


class Post(models.Model):
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name="posts")
    title = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, default=None)
    body = models.TextField()
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="posts")
    categories = models.ManyToManyField(Category, related_name="posts")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    featured_image = models.ForeignKey(
        Media, on_delete=models.CASCADE, null=True, blank=True, related_name="posts"
    )
    description = models.TextField(default="")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title
