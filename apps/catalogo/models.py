from django.db import models


class Libro(models.Model):

    id_libro = models.BigAutoField(
        primary_key=True
    )

    titulo = models.CharField(
        max_length=200
    )

    autor = models.CharField(
        max_length=150
    )

    editorial = models.CharField(
        max_length=150,
        null=True,
        blank=True
    )

    isbn = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True
    )

    descripcion = models.TextField(
        blank=True
    )

    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    imagen = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    class Meta:
        db_table = 'libro'
        verbose_name = 'Libro'
        verbose_name_plural = 'Libros'

        constraints = [
            models.CheckConstraint(
                condition=models.Q(precio__gte=0),
                name='ck_libro_precio_no_negativo'
            )
        ]

    def __str__(self):
        return self.titulo


class Genero(models.Model):

    id_genero = models.BigAutoField(
        primary_key=True
    )

    nombre = models.CharField(
        max_length=100,
        unique=True
    )

    descripcion = models.TextField(
        blank=True
    )

    class Meta:
        db_table = 'genero'
        verbose_name = 'Género'
        verbose_name_plural = 'Géneros'

    def __str__(self):
        return self.nombre


class LibroGenero(models.Model):

    id = models.BigAutoField(
        primary_key=True
    )

    libro = models.ForeignKey(
        Libro,
        on_delete=models.CASCADE,
        db_column='id_libro',
        related_name='libros_generos'
    )

    genero = models.ForeignKey(
        Genero,
        on_delete=models.CASCADE,
        db_column='id_genero',
        related_name='generos_libros'
    )

    class Meta:
        db_table = 'libro_genero'
        verbose_name = 'Relación libro-género'
        verbose_name_plural = 'Relaciones libro-género'

        constraints = [
            models.UniqueConstraint(
                fields=['libro', 'genero'],
                name='uq_libro_genero'
            )
        ]

    def __str__(self):
        return f"{self.libro.titulo} - {self.genero.nombre}"
