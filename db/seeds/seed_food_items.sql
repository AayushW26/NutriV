INSERT INTO food_items (
    id, name, brand, barcode, serving_size_g, calories_kcal, protein_g, carbs_g, fat_g,
    fiber_g, sugar_g, sodium_mg, saturated_fat_g, ingredients, source
)
VALUES
    (UUID(), 'Moong Dal Khichdi', NULL, NULL, 200, 220, 12, 36, 4, 6, 2, 220, 1.0,
     'rice, moong dal, cumin, turmeric, ghee, salt', 'seed'),
    (UUID(), 'Masala Oats', 'BrandX', '8901234567890', 40, 150, 5, 27, 4, 3, 1.5, 420, 1.2,
     'oats, spices, dehydrated vegetables, salt, flavor enhancer (msg)', 'seed');
