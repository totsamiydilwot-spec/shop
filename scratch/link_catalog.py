import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from apps.catalog.models import Category, Brand

def link_everything():
    # 1. Get Categories
    cats = {c.category_name: c for c in Category.objects.all()}
    
    # 2. Get Brands
    brands = {b.brand_name: b for b in Brand.objects.all()}

    # Mantiqiy bog'liqlik xaritasi
    mapping = {
        "Rolex": [
            "Klassik Soatlar", "Sport Soatlari", 
            "Oltin va Platina Soatlar", "G'avvoslar Soatlari",
            "Barchasi"
        ],
        "Patek Philippe Nautilus": [
            "Eksklyuziv Soatlar", "Klassik Soatlar", 
            "Oltin va Platina Soatlar", "Sport Soatlari"
        ],
        "Richard Mille": [
            "Sport Soatlari", "Skeleton Soatlar", "Eksklyuziv Soatlar"
        ],
        "Omega Speedmaster Moonwatch": [
            "Aviator Soatlari", "Klassik Soatlar", "Sport Soatlari", "Xronograflar"
        ],
        "Cartier Santos de Cartier": [
            "Ayollar Soatlari", "Klassik Soatlar", "Oltin va Platina Soatlar"
        ],
        "Piguet Royal Oak": [
            "Sport Soatlari", "Eksklyuziv Soatlar", "Skeleton Soatlar"
        ],
        "Vacheron Constantin Overseas": [
            "Eksklyuziv Soatlar", "Klassik Soatlar", "Vintaj Soatlar"
        ],
        ". Tudor Black": [
            "G'avvoslar Soatlari", "Sport Soatlari"
        ],
        "Test Brend": ["Test Kategoriya Editedsddsds"]
    }

    print("--- Bog'lash jarayoni boshlandi ---")
    
    for b_name, c_names in mapping.items():
        brand = brands.get(b_name)
        if not brand:
            print(f"(!) Brend topilmadi: {b_name}")
            continue
            
        for c_name in c_names:
            category = cats.get(c_name)
            if category:
                category.brands.add(brand)
                print(f"[OK] {b_name} -> {c_name}")
            else:
                print(f"(!) Kategoriya topilmadi: {c_name}")

    print("--- Jarayon yakunlandi ---")

if __name__ == "__main__":
    link_everything()
