
from django.db import models

# Gerenciador que exclui deletados
class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)

# Modelo Base
class BaseModel(models.Model):

    # Auditoria (Ponto: created_at, updated_at)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Soft Delete (Ponto: is_deleted)
    is_deleted = models.BooleanField(default=False)

    objects = SoftDeleteManager() 
    all_objects = models.Manager() 

    class Meta:
        abstract = True 
        ordering = ['-created_at']

    # Método para exclusão lógica
    def delete(self, *args, **kwargs):
        self.is_deleted = True
        self.save()