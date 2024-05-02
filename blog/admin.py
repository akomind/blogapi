from django.contrib import admin
from .models import Blog, Author, Category, Post, Media, MediaAltSize


class BlogAdmin(admin.ModelAdmin):
    list_display = ("title", "description", "domain", "created_at", "updated_at")
    search_fields = ("title", "description", "domain")
    list_filter = ("created_at", "updated_at")
    date_hierarchy = "created_at"

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        if db_field.name == "top_menu_categories":
            if request._obj_:
                kwargs["queryset"] = Category.objects.filter(blog=request._obj_)
            else:
                kwargs["queryset"] = Category.objects.none()
        return super().formfield_for_manytomany(db_field, request, **kwargs)

    def get_form(self, request, obj=None, **kwargs):
        request._obj_ = obj
        return super(BlogAdmin, self).get_form(request, obj, **kwargs)


class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "blog", "author", "created_at", "updated_at")
    search_fields = ("title", "blog", "author", "categories")
    list_filter = ("created_at", "updated_at")
    date_hierarchy = "created_at"
    prepopulated_fields = {"slug": ("title",)}


class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name", "bio", "blog")
    search_fields = ("name", "bio", "blog")
    list_filter = ("blog",)


class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "blog", "parent")
    search_fields = ("name", "description", "blog", "parent")
    list_filter = ("blog", "parent")


class MediaAdmin(admin.ModelAdmin):
    list_display = ("name", "file", "blog", "alt_text")
    search_fields = ("name", "file", "blog", "alt_text")
    list_filter = ("blog",)


admin.site.register(Blog, BlogAdmin)
admin.site.register(Author, AuthorAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Post, PostAdmin)
admin.site.register(Media)
admin.site.register(MediaAltSize)
