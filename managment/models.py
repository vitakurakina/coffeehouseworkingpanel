# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Categories(models.Model):
    id_category = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50)

    class Meta:
        managed = True
        db_table = 'categories'


class Descriptions(models.Model):
    id_description = models.AutoField(primary_key=True)
    text = models.TextField()

    class Meta:
        managed = True
        db_table = 'descriptions'


class Desserts(models.Model):
    id_dessert = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    id_category = models.ForeignKey(Categories, models.DO_NOTHING, db_column='id_category', blank=True, null=True)
    id_description = models.ForeignKey(Descriptions, models.DO_NOTHING, db_column='id_description', blank=True, null=True)
    id_item_type = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    is_avalaible = models.BooleanField(default=True, verbose_name="В наличии")
    photo = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'desserts'


class Drinks(models.Model):
    id_drink = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    id_category = models.ForeignKey(Categories, models.DO_NOTHING, db_column='id_category', blank=True, null=True)
    id_description = models.ForeignKey(Descriptions, models.DO_NOTHING, db_column='id_description', blank=True, null=True)
    id_type = models.ForeignKey('DrinksTypes', models.DO_NOTHING, db_column='id_type', blank=True, null=True)
    is_avalaible = models.BooleanField(default=True, verbose_name="В наличии")
    photo = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'drinks'


class DrinksPrices(models.Model):
    id_price = models.AutoField(primary_key=True)
    id_drink = models.ForeignKey(Drinks, models.DO_NOTHING, db_column='id_drink')
    id_size = models.ForeignKey('DrinksSizes', models.DO_NOTHING, db_column='id_size')
    price = models.DecimalField(max_digits=10, decimal_places=0, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'drinks_prices'


class DrinksSizes(models.Model):
    id_size = models.AutoField(primary_key=True)
    name = models.CharField(max_length=20, blank=True, null=True)
    capacity = models.CharField(max_length=5)

    class Meta:
        managed = True
        db_table = 'drinks_sizes'


class DrinksTypes(models.Model):
    id_type = models.AutoField(primary_key=True)
    name = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'drinks_types'

class IngredientsCategories(models.Model):
    id_ingredient_category = models.AutoField(primary_key=True)
    name = models.CharField(max_length=25)

    class Meta:
        managed = True # Теперь мы управляем этой таблицей
        db_table = 'ingredients_categories'
        ordering = ['name']

    def __str__(self):
        return self.name

class Ingredients(models.Model):
    id_ingridient = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50)
    is_allergen = models.IntegerField()
    is_vegan = models.IntegerField()
    in_stock = models.BooleanField(default=True, verbose_name="В наличии")
    id_category = models.ForeignKey(
        IngredientsCategories, 
        on_delete=models.SET_NULL, 
        db_column='id_ingredient_category', # Убедитесь, что в SQL колонку назвали так
        null=True, 
        blank=True,
        related_name='ingredients'
    )
    class Meta:
        managed = True
        db_table = 'ingredients'

    def save(self, *args, **kwargs):
        # 1. Сначала сохраняем сам ингредиент, чтобы база знала его новый статус
        super().save(*args, **kwargs)
        
        from .models import Recipes, Drinks
        
        # 2. Находим все напитки, в состав которых входит этот ингредиент
        affected_recipes = Recipes.objects.filter(id_ingredient=self.id_ingridient)
        
        for recipe in affected_recipes:
            drink = recipe.id_drink
            
            if not self.in_stock:
                # Если ингредиент закончился — просто выключаем напиток
                drink.is_avalaible = False
                drink.save()
            else:
                # Если ингредиент ВЕРНУЛСЯ в наличие — проверяем остальные ингредиенты напитка
                # Находим все ингредиенты для этого конкретного напитка
                other_ingredients_status = Recipes.objects.filter(id_drink=drink).values_list('id_ingredient__in_stock', flat=True)
                
                # Если среди ингредиентов нет ни одного со статусом False (0)
                if all(other_ingredients_status):
                    drink.is_avalaible = True
                else:
                    drink.is_avalaible = False
                
                drink.save()

    def __str__(self):
        return self.name


class Recipes(models.Model):
    id_recipe = models.AutoField(primary_key=True)
    id_drink = models.ForeignKey(Drinks, models.DO_NOTHING, db_column='id_drink')
    id_ingredient = models.ForeignKey(Ingredients, models.DO_NOTHING, db_column='id_ingredient')

    class Meta:
        managed = True
        db_table = 'recipes'


class Users(models.Model):
    id_user = models.AutoField(primary_key=True)
    login = models.CharField(max_length=15)
    email = models.CharField(max_length=50)
    password_hash = models.CharField(max_length=255)
    qr_token = models.CharField(max_length=65)
    bonus_amount = models.IntegerField()
    is_confirmed = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'users'


class Workers(models.Model):
    id_worker = models.AutoField(primary_key=True)
    name = models.CharField(max_length=25)
    lastname = models.CharField(max_length=25)
    position = models.CharField(max_length=25)
    login = models.CharField(max_length=25)
    password_hash = models.CharField(max_length=255)
    salary = models.DecimalField(max_digits=11, decimal_places=0)

    class Meta:
        managed = True
        db_table = 'workers'
