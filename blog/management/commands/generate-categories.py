import random
from django.core.management.base import BaseCommand, CommandError

from blog.models import Category, Blog

from blog.generator.categories import generate_categories


class Command(BaseCommand):
    help = "Use LLMs to generate categories for a blog."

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

        # sort randomly
        current_categories = list(current_categories)
        random.shuffle(current_categories)


        print(f"Current categories size: {len(current_categories)}")

        # Generate categories

        new_categories_obj = generate_categories(current_categories, current_blog, batch_size)
        for new_category_obj in new_categories_obj:
            # Create new category
            new_category = Category.objects.create(
                name=new_category_obj["name"],
                description=new_category_obj["description"],
                blog=current_blog,
            )

            if new_category_obj["parent"]:
                try:
                    parent_category = Category.objects.get(
                        name=new_category_obj["parent"]
                    )
                    new_category.parent = parent_category
                    new_category.save()
                except:
                    self.stdout.write(
                        self.style.ERROR(
                            f'Parent category not found: {new_category_obj["parent"]}'
                        )
                    )
                    continue

            self.stdout.write(self.style.SUCCESS(f"Created category: {new_category}"))
