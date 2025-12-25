from django.db import models

class Fine(models.Model):
    # Circulation transaction will be FK'd here to avoid circular imports in Circulation model, 
    # OR we put OneToOne in Circulation model. 
    # Better: Fine has a OneToOne with Transaction. 
    # But since Transaction isn't defined yet, and we are in Fines app...
    # We can use string reference 'circulation.BorrowTransaction'
    
    transaction = models.OneToOneField('circulation.BorrowTransaction', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    paid_status = models.BooleanField(default=False) 
    # or choices: PAID, PARTIAL, UNPAID
    
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Fine for Tx {self.transaction.id}: ${self.amount}"
    
    @property
    def balance(self):
        return self.amount - self.paid_amount
    
    @property
    def is_fully_paid(self):
        return self.paid_amount >= self.amount
