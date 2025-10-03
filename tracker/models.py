from django.db import models

# Create your models here.


class Income(models.Model):
    CATEGORY_CHOICES = [
        ('salary', 'Salary'),
        ('universal_credit', 'Universal Credit'),
    ]

    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField()

    def __str__(self):
        return f"{self.get_category_display()} - £{self.amount}"


class Expense(models.Model):
    CATEGORY_CHOICES = [
        ('gym', 'Gym'),
        ('food', 'Food'),
        ('travel', 'Travel'),
        ('subscriptions', 'Subscriptions'),
        ('nightout', 'Night Out'),
        ('holiday', 'Holiday'),
        ('shopping', 'Shopping'),
        ('bills', 'Bills'),
        ('rent', 'Rent'),
        ('other', 'Other'),
    ]

    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField()

    def __str__(self):
        return f"{self.get_category_display()} - £{self.amount}"
