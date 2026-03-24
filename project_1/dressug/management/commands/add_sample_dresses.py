from django.core.management.base import BaseCommand
from dressug.models import Dress


class Command(BaseCommand):
    help = 'Add sample dress data to the database'

    def handle(self, *args, **options):
        dresses = [
            # Male Casual
            Dress(name='Casual T-Shirt & Jeans', gender='M', occasion='casual', color='Blue', weather='moderate', description='Light blue t-shirt with comfortable jeans'),
            Dress(name='Casual Shirt & Shorts', gender='M', occasion='casual', color='White', weather='hot', description='White casual shirt with shorts'),
            Dress(name='Casual Sweater & Pants', gender='M', occasion='casual', color='Gray', weather='cold', description='Gray sweater with casual pants'),
            
            # Male Formal
            Dress(name='Business Suit', gender='M', occasion='formal', color='Black', weather='moderate', description='Classic black business suit with tie'),
            Dress(name='Formal White Shirt & Tie', gender='M', occasion='formal', color='White', weather='moderate', description='White formal shirt with elegant tie'),
            
            # Male Party
            Dress(name='Party Shirt & Trousers', gender='M', occasion='party', color='Dark Blue', weather='moderate', description='Dark blue party shirt with black trousers'),
            
            # Male Sports
            Dress(name='Sports T-Shirt & Shorts', gender='M', occasion='sports', color='Black', weather='hot', description='Black sports t-shirt with athletic shorts'),
            Dress(name='Sports Jersey', gender='M', occasion='sports', color='Red', weather='moderate', description='Red sports jersey with shorts'),
            
            # Female Casual
            Dress(name='Casual Dress', gender='F', occasion='casual', color='Pink', weather='moderate', description='Light pink casual dress with comfort fit'),
            Dress(name='Casual Jeans & Top', gender='F', occasion='casual', color='Blue', weather='moderate', description='Blue jeans with white casual top'),
            Dress(name='Casual Skirt & Blouse', gender='F', occasion='casual', color='White', weather='hot', description='White casual blouse with light skirt'),
            
            # Female Formal
            Dress(name='Formal Gown', gender='F', occasion='formal', color='Black', weather='moderate', description='Elegant black formal gown'),
            Dress(name='Formal Dress', gender='F', occasion='formal', color='Navy', weather='moderate', description='Navy blue formal dress with accessories'),
            
            # Female Party
            Dress(name='Party Dress', gender='F', occasion='party', color='Red', weather='moderate', description='Stunning red party dress'),
            Dress(name='Cocktail Dress', gender='F', occasion='party', color='Gold', weather='moderate', description='Golden cocktail dress with sparkles'),
            
            # Female Sports
            Dress(name='Sports Top & Leggings', gender='F', occasion='sports', color='Black', weather='hot', description='Black sports top with athletic leggings'),
            Dress(name='Yoga Wear', gender='F', occasion='sports', color='Purple', weather='moderate', description='Purple yoga outfit'),
        ]
        
        for dress in dresses:
            dress.save()
        
        self.stdout.write(self.style.SUCCESS(f'Successfully added {len(dresses)} sample dresses'))
