from django.db import models
from django.contrib.auth.models import AbstractUser
from expenses.manager import TransactionQuerySet

# Create your models here.
class User(AbstractUser):
    pass

class Category(models.Model):

    CATEGORY_TYPES = (
        ('income', 'Income'),
        ('expense', 'Expense'),
    )

    name = models.CharField(
        max_length=50
    )

    icon = models.CharField(
        max_length=100,
        blank=True,
        default=''
    )

    category_type = models.CharField(
        max_length=10,
        choices=CATEGORY_TYPES,
        default='expense'
    )

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name 
        
class Transaction(models.Model):
    TRANSACTION_TYPE=(
        ('income','Income'),
        ('expense','Expense'),
    )
    user=models.ForeignKey(User, on_delete=models.CASCADE)
    category=models.ForeignKey(Category,on_delete=models.CASCADE)
    merchant = models.CharField(
        max_length=100,
        blank=True,
        default=''
    )
    type=models.CharField( max_length=10,choices=TRANSACTION_TYPE)
    amount=models.DecimalField( max_digits=10, decimal_places=2)
    time=models.DateField()  
    objects=TransactionQuerySet.as_manager()
    def __str__(self):
        return f"{self.type} of {self.amount} on {self.time} by {self.user}" 
    class Meta: 
        ordering=['-time']   


class UpcomingPayment(models.Model):

    FREQUENCY_CHOICES = (
        ('once', 'One Time'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='upcoming_payments'
    )

    title = models.CharField(max_length=100)

    merchant = models.CharField(
        max_length=100,
        blank=True,
        default=''
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    due_date = models.DateField()

    frequency = models.CharField(
        max_length=10,
        choices=FREQUENCY_CHOICES,
        default='once'
    )

    paid_at = models.DateTimeField(
        null=True,
        blank=True
    )

    transaction = models.OneToOneField(
        Transaction,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['due_date', 'id']

        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name='upcoming_payment_positive_amount'
            )
        ]

    def __str__(self):
        return f"{self.title} - {self.amount}"        