from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from catalog.models import Category, Author, Publisher, Book, BookCopy
from django.utils import timezone
import random

class Command(BaseCommand):
    help = 'Seeds the database with initial data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        # 1. Groups
        librarian_group, _ = Group.objects.get_or_create(name='Librarian')
        member_group, _ = Group.objects.get_or_create(name='Member')

        # 2. Users
        if not User.objects.filter(username='librarian').exists():
            lib_user = User.objects.create_user('librarian', 'lib@example.com', 'pass123', is_staff=True)
            lib_user.groups.add(librarian_group)
            lib_user.profile.phone = '1234567890'
            lib_user.profile.address = 'Library HQ'
            lib_user.profile.membership_id = 'LIB001'
            lib_user.profile.save()
            self.stdout.write('Created librarian user: librarian/pass123')

        if not User.objects.filter(username='member').exists():
            mem_user = User.objects.create_user('member', 'mem@example.com', 'pass123')
            mem_user.groups.add(member_group)
            mem_user.profile.phone = '0987654321'
            mem_user.profile.address = 'Member St.'
            mem_user.profile.membership_id = 'MEM001'
            mem_user.profile.save()
            self.stdout.write('Created member user: member/pass123')

        # 3. Categories
        cats = ['Fiction', 'Science', 'History', 'Technology', 'Biography']
        cat_objs = []
        for name in cats:
            obj, _ = Category.objects.get_or_create(name=name)
            cat_objs.append(obj)

        # 4. Authors
        authors = ['J.K. Rowling', 'George Orwell', 'Stephen Hawking', 'Isaac Asimov']
        auth_objs = []
        for name in authors:
            obj, _ = Author.objects.get_or_create(name=name)
            auth_objs.append(obj)

        # 5. Publishers
        pubs = ['Penguin', 'HarperCollins', 'Oxford Press']
        pub_objs = []
        for name in pubs:
            obj, _ = Publisher.objects.get_or_create(name=name)
            pub_objs.append(obj)

        # 6. Books
        books_data = [
            # Fiction
            ('1984', '9780451524935', cat_objs[0], auth_objs[1], pub_objs[0], 1949, 'covers/mystery.png'),
            ('The Great Gatsby', '9780743273565', cat_objs[0], auth_objs[0], pub_objs[1], 1925, 'covers/fantasy.png'),
            ('Foundation', '9780553293357', cat_objs[0], auth_objs[3], pub_objs[1], 1951, 'covers/scifi.png'),
            
            # Science
            ('A Brief History of Time', '9780553380163', cat_objs[1], auth_objs[2], pub_objs[2], 1988, 'covers/history.png'),
            ('Cosmos', '9780345331358', cat_objs[1], auth_objs[2], pub_objs[0], 1980, 'covers/scifi.png'),
            ('The Selfish Gene', '9780192860828', cat_objs[1], auth_objs[2], pub_objs[2], 1976, 'covers/technology.png'),
            
            # History
            ('Sapiens', '9780062316097', cat_objs[2], auth_objs[1], pub_objs[1], 2011, 'covers/history.png'),
            ('The Silk Roads', '9781101912379', cat_objs[2], auth_objs[1], pub_objs[0], 2015, 'covers/biography.png'),
            ('Guns, Germs, and Steel', '9780393317558', cat_objs[2], auth_objs[2], pub_objs[2], 1997, 'covers/technology.png'),
            
            # Technology
            ('Clean Code', '9780132350884', cat_objs[3], auth_objs[3], pub_objs[1], 2008, 'covers/technology.png'),
            ('The Innovators', '9781476708690', cat_objs[3], auth_objs[3], pub_objs[0], 2014, 'covers/scifi.png'),
            ('Zero to One', '9780804139298', cat_objs[3], auth_objs[3], pub_objs[2], 2014, 'covers/history.png'),
            
            # Biography
            ('Steve Jobs', '9781451648539', cat_objs[4], auth_objs[2], pub_objs[0], 2011, 'covers/biography.png'),
            ('Einstein', '9780743264730', cat_objs[4], auth_objs[2], pub_objs[1], 2007, 'covers/history.png'),
            ('Long Walk to Freedom', '9780316548182', cat_objs[4], auth_objs[2], pub_objs[2], 1994, 'covers/mystery.png'),
        ]

        for title, isbn, cat, auth, pub, year, cover in books_data:
            book, created = Book.objects.get_or_create(
                isbn=isbn,
                defaults={
                    'title': title,
                    'category': cat,
                    'publisher': pub,
                    'publish_year': year,
                    'language': 'English',
                    'cover_image': cover
                }
            )
            if created:
                book.authors.add(auth)
                # Create 3 copies for each book
                for i in range(1, 4):
                    BookCopy.objects.create(
                        book=book,
                        copy_code=f"{isbn}-{i}",
                        status='AVAILABLE'
                    )

        self.stdout.write(self.style.SUCCESS('Successfully seeded database!'))
