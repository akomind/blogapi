import json
import random
import requests
from django.core.management.base import BaseCommand, CommandError
from django.core.files.temp import NamedTemporaryFile
from blog.models import Category, Blog, Author, Post, Media
from django.utils.text import slugify
from blog.generator.posts import generate_posts
from blog.generator.image import generate_image, parse_ia_image_bbcode
from django.core.files.base import ContentFile
from blog.generator.image import optimize_image


class Command(BaseCommand):
    help = "Use LLMs to generate posts for a blog."

    def add_arguments(self, parser):
        parser.add_argument(
            "blog_id", type=int, help="ID of the blog to generate categories for."
        )
        parser.add_argument(
            "batch_size",
            type=int,
            help="Number of categories to generate at a time.",
            default=1,
            nargs="?",
        )

    def handle(self, *args, **options):
        blog_id = options["blog_id"]
        batch_size = options["batch_size"]

        self.stdout.write(
            f"Generating categories for blog ID {blog_id} in batches of {batch_size}."
        )

        current_blog = Blog.objects.get(pk=blog_id)
        current_categories = Category.objects.filter(blog_id=blog_id)
        current_authors = Author.objects.filter(blog_id=blog_id)
        current_posts = Post.objects.filter(blog_id=blog_id).values(
            "title", "author", "categories"
        )

        # sort randomly
        current_categories = list(current_categories)
        random.shuffle(current_categories)

        current_authors = list(current_authors)
        random.shuffle(current_authors)

        current_posts = list(current_posts)
        random.shuffle(current_posts)

        print(f"Current posts size: {len(current_posts)}")
        print(f"I'll generate {batch_size} new posts for this blog, by author.")

        for author in current_authors:
            new_posts_obj = generate_posts(
                current_posts, author, current_categories, batch_size
            )

            print(f"Generated {len(new_posts_obj)} new posts for author {author.name}.")

            for post in new_posts_obj:
                print(f"Creating post {post['title']} for author {author.name}.")

                post["body"] = parse_ia_image_bbcode(
                    post["body"], current_blog, post["title"]
                )

                featured_image_url = generate_image(post["featured_image_description"])
                image = requests.get(featured_image_url)

                if image.status_code != 200:
                    raise CommandError(
                        f"Failed to download image from {featured_image_url}"
                    )

                img_temp = NamedTemporaryFile(delete=True)
                img_temp.write(image.content)
                img_temp.flush()
                img_temp.seek(0)

                img_temp_final = NamedTemporaryFile(delete=True)

                optimize_image(img_temp.name, img_temp_final.name)

                media_instance = Media(
                    name=post["title"],
                    file=ContentFile(
                        img_temp_final.read(),
                        name=f"{current_blog.domain}/{slugify(post['title'])}.webp",
                    ),
                    blog=current_blog,
                    alt_text=post["featured_image_description"],
                )
                media_instance.save()

                new_post = Post(
                    blog=current_blog,
                    title=post["title"],
                    slug=slugify(post["title"]),
                    author=author,
                    body=post["body"],
                    description=post["description"],
                    featured_image=media_instance,
                )

                new_post.save()

                new_post.categories.set(
                    Category.objects.filter(
                        name__in=[cat.strip() for cat in post["categories"]]
                    )
                )

                new_post.save()

                current_posts = Post.objects.filter(blog_id=blog_id).values(
                    "title", "author", "categories"
                )

                current_posts = list(current_posts)
                random.shuffle(current_posts)

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Successfully created post {new_post.title} for author {author.name}."
                    )
                )

        self.stdout.write(self.style.SUCCESS("Successfully generated posts."))
