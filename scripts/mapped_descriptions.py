import json

# Descriptions mapped by article_id
DESCRIPTIONS = {
    389696001: (
        "Keep your baby comfortable and calm with this soft, breathable cotton swaddle blanket in a warm mustard shade.",
        "The Baby Republic Swaddle Mustard 100 x 120 cm is designed to provide gentle security and cozy comfort for your little one. Made from soft, breathable fabric and generously sized at 100 x 120 cm, it is versatile for swaddling, nursing coverage, or stroller shading."
    ),
    431307004: (
        "A supportive and easy-to-clean feeding tub chair designed for comfortable everyday mealtime support.",
        "The Baby Things Feeding Tub Chair Blue Grey Marengo offers a stable, ergonomic seating solution for your baby during mealtimes. Built with durable, wipe-clean materials, it helps support comfortable upright posture while blending seamlessly with modern nursery decor."
    ),
    17526: (
        "An easily absorbable liquid iron supplement with a delicious tutti-fruitti flavour to support healthy energy levels.",
        "Chela-Fer Tutti-Fruitti Flavour Iron Supplement Syrup 150ml helps prevent dietary iron deficiency by supporting the formation of healthy red blood cells. Its great-tasting liquid formulation ensures pleasant, fuss-free daily supplementation for both children and adults."
    ),
    335246: (
        "An engaging interactive Peppa Pig toy telephone featuring fun sounds and bright character graphics.",
        "The Laceys Peppa Pig Telephone encourages imaginative play and early communication development in young children. Featuring cheerful Peppa Pig artwork and interactive push buttons, this toy telephone provides hours of playful learning and entertainment."
    ),
    3211: (
        "A soothing herbal inhalant oil blend formulated to help ease nasal congestion and promote clear breathing.",
        "Vitaforce Herbals Olbas Inhalant Oil 20ml combines aromatic plant oils to provide natural, comforting relief from blocked noses and seasonal breathing discomfort. Simply add a few drops to a handkerchief or hot water for gentle, soothing vapours."
    ),
    447902: (
        "A hypoallergenic growing-up milk powder tailored for young children aged 12 to 36 months.",
        "Nestlé NAN Special Pro HA From 12 - 36 Months Milk Powder 800g is formulated with partially hydrolysed whey protein to reduce allergenicity. Enriched with essential vitamins and minerals, it supports balanced growth and healthy immune function in growing toddlers."
    ),
    417728002: (
        "A durable genuine cowhide leather weightlifting belt designed for superior lumbar and abdominal support.",
        "The Biogen Leather Belt Cowhide Medium provides heavy-duty core stability and lower-back reinforcement during intense strength training and lifting sessions. Constructed from premium cowhide with a sturdy metal buckle, it ensures secure, lasting performance in the gym."
    ),
    167551003: (
        "A low-calorie, guilt-free blueberry thick sauce ideal for drizzling over pancakes, porridge, or desserts.",
        "Lean Gourmet Thick Sauce 500ml Blueberry delivers luscious fruity flavour without excess calories or added sugar. Perfect as a topping for healthy baking, oats, or yoghurt, it lets you enjoy rich, delicious flavour while maintaining your dietary goals."
    ),
    324734002: (
        "Gentle, fragrance-free cleansing wipes designed for sensitive baby hands and delicate faces.",
        "Vital Baby Hygiene Hand And Face Wipes Fragrance Free 30's are specially formulated to clean away everyday mess quickly and gently. Infused with mild, skin-friendly ingredients, these soft wipes provide reliable, tear-free cleansing at home or on the go."
    ),
    462031: (
        "A captivating and romantic eau de toilette featuring elegant floral and amber notes for everyday wear.",
        "Days Amor Eau De Toilette 100ml offers a charming, uplifting fragrance profile crafted with delicate florals and warm undertones. Light yet memorable, it makes a versatile daily scent that adds a touch of sophistication to any occasion."
    ),
    201683003: (
        "A zero-sugar isotonic sports beverage delivering fast hydration and essential vitamins with a crisp multifruit taste.",
        "Oshee Sport Zero Multifruit 750ml is formulated to support optimal hydration and electrolyte replenishment during physical activity. Free from added sugars and enriched with B-vitamins, it keeps you refreshed and energized throughout training."
    ),
    476220: (
        "A luxurious fragrance gift set featuring the iconic Classique eau de toilette with a travel spray and body lotion.",
        "The Jean Paul Gaultier Classique Gift Set includes a 100ml Eau De Toilette, a 6ml travel spray, and a 75ml perfumed body lotion. Celebrating sensual floral-amber notes with sweet orange blossom and vanilla, this elegant collection offers a layered, lasting scent experience."
    ),
    427462004: (
        "Wholesome energy bars crafted with natural honey and macadamia nuts for sustained athletic endurance.",
        "The 32Gi Race Pro Bar Honey Macadamia 5 x 25g provides balanced, easily digestible energy designed to support endurance athletes during training and racing. Made with quality honey and rich macadamia nuts, each bar delivers reliable, non-spiking nutritional fuel."
    ),
    200366: (
        "A warming, revitalising herbal tea infusion blending aromatic cinnamon with pure antioxidant-rich green tea.",
        "BST Cinnamon & Green Tea 20 Teabags combines the gentle spiciness of cinnamon with the crisp antioxidant benefits of green tea. Naturally uplifting, this soothing herbal infusion supports daily wellness and digestive vitality in every cup."
    ),
    421950003: (
        "Sweet, succulent whole frozen strawberries picked at peak ripeness for smoothies, baking, and snacking.",
        "Früt Frozen Whole Strawberries 500g offers individually quick-frozen strawberries that retain their natural sweetness, vibrant colour, and vital nutrients. Ideal for blending into morning smoothies, topping breakfast bowls, or incorporating into wholesome baked goods."
    ),
    388521: (
        "Pure and creamy dry-roasted peanut butter made with 100% peanuts and zero added sugar or oils.",
        "ButtaNutt 100% Peanut Butter 250g is crafted entirely from slow-roasted South African peanuts ground to a smooth, delicious spread. Rich in plant protein and natural fats, it provides clean, wholesome nourishment for toasts, smoothies, and baking."
    ),
    477497: (
        "High-potency omega-3 fish oil capsules providing concentrated EPA and DHA for cardiovascular and cognitive support.",
        "Biogen Omega Supreme 150 Capsules delivers molecularly purified fish oil rich in essential omega-3 fatty acids EPA and DHA. Designed to promote heart health, joint flexibility, and brain function, it offers comprehensive nutritional support for active lifestyles."
    ),
    217192: (
        "A precision crystal glass nail file designed to shape and smooth natural nails gently without splitting.",
        "The Elegant Touch Implements Nail File Crystal Glass features a durable etched glass surface that seals nail edges as it files. Hygienic, washable, and long-lasting, it helps prevent chipping and peeling for polished, salon-quality manicures."
    ),
    188800013: (
        "A silky, highly pigmented mono eyeshadow in a vibrant green shade for stunning, buildable eye looks.",
        "Michelle Ori Compact Mono Eyeshadow 486 Green delivers rich, velvety color with smooth blendability and lasting wear. Packaged in a sleek portable compact, it effortlessly enhances your eyes with a soft shimmer and vivid colour payoff."
    ),
    293407: (
        "A deeply moisturising hand cream infused with antiseptic properties to protect and soften dry hands.",
        "Healing Hands Sanitising Hand Creme 75ml provides dual-action care by combining broad-spectrum hygiene protection with intensive skin hydration. Formulated with skin-nourishing emollients, it leaves hands feeling soft, supple, and comfortably protected."
    ),
    387583: (
        "A concentrated anti-ageing overnight elixir formulated to smooth, firm, and restore skin radiance while you sleep.",
        "Gatineau Age Benefit Premium Anti Ageing Overnight Elixir 30ml works overnight to replenish tired skin, soften fine lines, and enhance skin elasticity. Infused with targeted anti-ageing actives, it promotes a firmer, brighter, and deeply revitalised complexion by morning."
    ),
    218409001: (
        "A purifying daily face wash enriched with natural oak charcoal to target excess oil and clear impurities.",
        "L'Oréal Paris Men Expert Pure Charcoal Purifying Daily Face Wash 100ml is engineered specifically for men's skin to combat shine, dirt, and clogged pores. Its magnetic charcoal formula captures daily build-up, leaving skin looking fresh, clean, and energized."
    ),
    206902005: (
        "A gentle balancing shampoo formulated with lime extract to refresh greasy scalps and regulate excess sebum.",
        "Natur Vital Sensitive Hair Shampoo Lime Oily Hair 300ml provides a mild, purifying wash for hair prone to oiliness. Enriched with natural lime and plant extracts, it rebalances the scalp, enhances hair vitality, and leaves hair naturally lightweight and clean."
    ),
    474136003: (
        "A creamy, waterproof eyeshadow stick in intense military green for effortless all-day wear.",
        "Deborah Milano 24Ore Color Power Eyeshadow Stick 13 Military Green 1.4g glides across the lids with creamy intensity and dries down to a transfer-proof, crease-resistant finish. Built with a built-in sharpener, it ensures precise, dramatic eye application on the go."
    ),
    77035003: (
        "A soothing 48-hour roll-on antiperspirant formulated specifically to protect sensitive underarm skin.",
        "Garnier Roll-on Lady 50ml Sensitive delivers reliable, long-lasting sweat and odour protection without irritating delicate skin. Infused with gentle, alcohol-free ingredients, it keeps underarms dry, comfortable, and softly scented all day."
    ),
    475605: (
        "An ultra-rich, barrier-restoring face cream refill designed to soothe and nourish dry, delicate skin.",
        "SKOON. Wrap Me Up Ultra-Thick Comforting Face Cream Refill 30ml delivers intensive lipid replenishment and moisture barrier reinforcement. Packed with soothing natural botanical butters, it calms irritation and envelops skin in lasting hydration."
    ),
    467128004: (
        "A hydrating liquid blush delivering a fresh, dewy flush of dragon fruit colour with radiant glow.",
        "Nyx Professional Makeup Fat Cheeks Dragon Fruit Drip blends effortlessly into cheeks for a juicy, natural pop of colour. Formulated with lightweight hydrating ingredients, it imparts a long-lasting luminous finish that brightens your complexion."
    ),
    206561: (
        "An innovative fizzing face mask that opens pores and dissolves blackheads in just a few minutes.",
        "Dermalogica Clear Start Blackhead Clearing Fizz Mask 50ml uses an active effervescent formula to target stubborn blackheads and purify congested skin. Enriched with sulfur and botanical extracts, it clears excess sebum and calms breakout-prone skin."
    ),
    452078: (
        "A fortified vanilla-flavoured nutritional milk drink formulated to support growing young children.",
        "Novalac Junior Vanilla Flavoured Nutritional Drink 800g is tailored for active toddlers to supply essential vitamins, calcium, and iron. Its pleasant vanilla taste encourages easy acceptance while providing balanced nutrition to complement everyday meals."
    ),
    476144001: (
        "A low-GI, nutrient-dense strawberry nutritional shake formulated specifically for individuals managing diabetes.",
        "Replace Diabetic Strawberry Flavoured Shake 850g provides a balanced blend of slow-release carbohydrates, quality protein, and essential micronutrients. Designed to assist in blood sugar management, it makes a satisfying, convenient meal replacement or snack."
    ),
    332704002: (
        "A crunchy, nutrient-dense granola cereal combining whole grains and smart nutrition in an original flavour.",
        "FUTURELIFE Smart Food Original Flavour Granola Crunch 700g offers a wholesome breakfast option high in dietary fibre, protein, and essential vitamins. Baked to a satisfying crunch, it delivers sustained energy to power your morning routine."
    ),
    326035: (
        "A refreshing herbal tea blend formulated with natural botanicals to support weight management and digestion.",
        "Tony Ferguson Slender Tea 20 Bags combines traditional cleansing herbs to encourage gentle metabolic support and healthy digestion. Light and revitalising, this caffeine-free tea is a soothing addition to any daily wellness program."
    ),
    1464: (
        "A traditional, smooth baby mabele sorghum porridge enriched with vitamins and minerals for babies from 6 months.",
        "PURITY From 6 Months Original Mabele Baby's Soft Porridge 350g is crafted from wholesome sorghum to introduce your baby to varied grains. Easy to digest and fortified with essential nutrients, it provides a gentle, satisfying first cereal."
    ),
    335240005: (
        "An educational flash card set designed to help early learners connect words with clear pictorial illustrations.",
        "School Zone Picture Words Flash Cards 56 Cards introduces young children to fundamental reading vocabulary through colourful imagery and clear word labels. An engaging learning tool, it builds phonics recognition and early reading confidence."
    ),
    306097: (
        "An interactive musical activity table designed to foster creative discovery and motor skills in babies aged 6 to 36 months.",
        "The Baby Einstein Discovering Music Activity Table 6-36m features piano keys, drum pads, and multilingual sounds in English, Spanish, and French. With grow-with-me removable legs, it provides endless sensory exploration for sitting or standing play."
    ),
    454701002: (
        "A decadent multi-layered protein bar offering delicious cookies flavour with high protein and low sugar.",
        "Myprotein Layered Bar Cookies 60g features six irresistible layers of taste and texture, including crispy nuggets and smooth protein dough. Supplying over 20g of quality protein, it is the ultimate post-workout treat or on-the-go fuel."
    ),
    475586001: (
        "A gentle herbal infant drops formula formulated to soothe mild colic, tummy cramps, and digestive discomfort.",
        "Flordis ColiDrops Herbal Infant Drops 20ml contains standardized botanical extracts that gently ease trapped wind and abdominal spasms in infants. Mild and naturally comforting, it helps settle fussy tummies to promote peaceful rest."
    ),
    476203: (
        "A bold, magnetic woody aromatic eau de parfum that exudes timeless masculinity and contemporary power.",
        "K By Dolce & Gabbana Intense Eau De Parfum 100ml opens with vibrant blood orange and Sicilian lemon blended with creamy fig and warm leather. Intense and sensual, it leaves an unforgettable trail crafted for the modern, charismatic man."
    ),
    447477002: (
        "Nutritious, naturally gluten-free millet grain ideal for healthy salads, warm side dishes, or wholesome porridge.",
        "Health Connection Whole Millet 500g is a versatile, ancient whole grain rich in plant-based minerals and dietary fibre. With a mild nutty flavour and light texture, it serves as a wonderful alternative to rice, quinoa, and couscous."
    ),
    388910: (
        "A soothing herbal body lotion infused with calming lavender and soothing arnica to nourish tired skin.",
        "Herbal Choice Lavender & Arnica Body Lotion 400ml delivers comforting moisture while easing daily body tension. Fast-absorbing and enriched with natural plant extracts, it leaves skin feeling deeply hydrated, supple, and relaxed."
    ),
    476100003: (
        "A nourishing hair milk and leave-in conditioner formulated to detangle, soften, and hydrate curls and coils.",
        "Black Pearl Hair Care Nourishing Hair Milk 250ml provides lightweight, moisture-rich conditioning without weighing down natural texture. Infused with natural oils, it restores shine, controls frizz, and protects hair against daily dryness."
    ),
    481835: (
        "A refreshing, matte-finish sorbet face cream enriched with fruit acids to hydrate and rebalance oily skin.",
        "Garnier Sorbet Cream Acid Fresh and Matte provides instant cooling hydration with an ultra-light gel-cream texture. Formulated to control excess sebum and refine skin texture, it leaves the complexion visibly fresh, smooth, and shine-free."
    ),
    469530: (
        "An intensely alluring floral oriental fragrance combining bold Bulgarian rose with sensual amber and precious woods.",
        "Philipp Plein Rose Intense Eau De Parfum 90ml is an opulent, unapologetically luxurious fragrance crafted with rich Damask rose and dark woody facets. Designed to turn heads, it envelops the wearer in a sophisticated, long-lasting trail."
    ),
    428512: (
        "A compact, travel-friendly body spray featuring a sweet, vibrant fragrance mist for instant on-the-go refreshment.",
        "So...? Sweet Pea Body Mist 50ml offers a playful burst of delicate sweet pea and soft floral blossoms. Perfectly sized for your handbag or gym kit, it provides a light, uplifting scent whenever you need a quick refresh."
    ),
    473721004: (
        "A dual-action sports electrolyte and energy fuel designed to maintain hydration and power sustained endurance.",
        "Biogen Isotonic Plus Naartjie 810g delivers a scientifically balanced blend of carbohydrates and essential electrolytes to prevent dehydration and muscle fatigue. Refreshingly flavoured in sweet naartjie, it supports peak athletic stamina."
    ),
    201083: (
        "A natural sea salt nasal spray formulated to gently clear nasal passages and restore comfortable breathing.",
        "Otrivin Natural Daily Nasal Spray 100ml provides sterile isotonic sea salt solution to wash away allergens, mucus, and dust from blocked nasal cavities. Suitable for daily hygiene, it moisturises dry nasal lining without medicinal additives."
    ),
    204899: (
        "A richly restorative night cream that works overnight to renew skin texture and diminish visible fine lines.",
        "Eucerin Hyaluron-Filler Night Cream 50ml combines high and low molecular hyaluronic acid with bio-active glycine saponin to plump deep wrinkles. Deeply nourishing, it supports skin's natural nocturnal regeneration for smooth, radiant skin."
    ),
    448374003: (
        "A high-protein, low-carb chocolate indulgence bar perfect for healthy snacking on the go.",
        "USN Trust Crunch White Chocolate Cookie Dough Bar 60g delivers 20g of premium protein enveloped in crisp white chocolate and cookie dough pieces. Free from added sugars, it provides decadent, guilt-free post-workout fuel."
    ),
    475565004: (
        "An essential electrolyte sachet drink mix designed to optimize hydration without sugar or artificial additives.",
        "Revive Daily Electrolytes Peach 30 Sachets offers pure, balanced hydration powered by sodium, potassium, and magnesium. Conveniently packaged in single-serve sticks, it dissolves quickly into water for clean, crisp peach-flavoured refreshment."
    ),
    93090: (
        "Effervescent orange-flavoured tablets formulated with vitamin C and herbal extracts to support seasonal immune health.",
        "Flugon Fizzy Orange Colds Flu & Allergies Effervescent Tablets 12 Pack provides comprehensive immune defense against seasonal symptoms. Packed with targeted nutrients and plant extracts, it helps reduce the severity of cold and allergy discomfort."
    ),
    158851: (
        "A deeply replenishing night cream infused with organic green rooibos extract to nourish and firm mature skin.",
        "African Extracts Rooibos Advantage Night Cream 50ml harnesses the potent antioxidant power of rooibos and plant peptides to restore skin elasticity overnight. Deeply hydrating, it softens fine lines to reveal a refreshed, supple morning complexion."
    ),
    22738: (
        "Probiotic flora capsules formulated to support gut health, digestive balance, and microflora restoration.",
        "Cipla Lactovita Intestinal Flora Capsules 30 Pack provides beneficial probiotic cultures that help maintain healthy intestinal bacteria balance. Ideal during or after antibiotic use, it supports digestive comfort and overall intestinal wellbeing."
    ),
    454690: (
        "A deeply revitalising 3-in-1 shower gel formulated with natural microfine clay to thoroughly cleanse body, face, and hair.",
        "NIVEA MEN DEEP Extreme 3-in-1 Shower Gel 500ml absorbs dirt and impurities without drying out the skin. Delivering a masculine, dark wood fragrance, it leaves skin and hair thoroughly cleansed, refreshed, and comfortably conditioned."
    ),
    426109: (
        "An intensive bio-regenerating eye contour serum developed to reduce the appearance of wrinkles and under-eye bags.",
        "Bionike Anti-age Bio-eye Contour Serum 15ml delivers concentrated anti-ageing actives to the delicate eye area to firm skin and diminish dark circles. Formulated for sensitive skin, it restores brightness and smoothness around the eyes."
    ),
    462798001: (
        "A travel-sized eyeshadow palette featuring highly pigmented matte and shimmer shades for versatile eye makeup looks.",
        "Catrice Tiny Treasures Eyes Palette 010 offers a curated selection of coordinating shades that blend effortlessly across the eyelids. Compact and versatile, it lets you transition from subtle daytime elegance to dramatic evening eye artistry."
    ),
    204648: (
        "A refreshing micellar cleansing jelly that melts away makeup and impurities while locking in natural hydration.",
        "Johnson's Fresh Hydration Micellar Cleansing Jelly 200ml is infused with pure rose water to lift waterproof makeup effortlessly. Its unique jelly texture gently cleanses without tugging or stripping moisture, leaving skin dew-fresh and clean."
    ),
    449284: (
        "A soothing lip treatment balm providing long-lasting moisturisation and sun protection with a sweet cherry taste.",
        "Lipsano Cherry 7g provides intensive lip care formulated with lanolin and UV filters to protect chapped or sun-exposed lips. Rich and comforting, it replenishes dry lips while leaving a subtle cherry flavour."
    ),
    449720003: (
        "A lightweight skin tint with SPF 30 that evens out skin tone while providing broad-spectrum sun defense.",
        "Essence 60 SPF 30 Skin Tint 30ml offers breathable, natural coverage that blurs imperfections with a radiant, skin-like finish. Fortified with SPF 30, it delivers essential daily protection against UV damage in an easy-to-blend formula."
    ),
    324430003: (
        "A zesty citrus liquid hand wash that cleanses away dirt while leaving hands comfortably refreshed and soft.",
        "Ef-active Hand Wash Citrus 500ml gently cleanses and refreshes hands with an invigorating burst of citrus fragrance. Formulated with mild lathering agents, it provides reliable daily hand hygiene without over-drying the skin."
    ),
    203472: (
        "An intensive nourishing hair serum infused with pure Moroccan argan oil to tame frizz and boost radiant shine.",
        "Two Oceans Argan Oil Intense Hair Serum 100ml delivers deep conditioning and heat protection to dry, unruly hair strands. Absorbing quickly without grease, it seals split ends and leaves hair silky, luminous, and manageable."
    ),
    325087: (
        "An interactive jungle sound book featuring tabbed pages and realistic animal sounds for toddlers.",
        "Igloo Books Noisy Jungle My First Tabbed Sound Book 10 Pages invites little explorers to press buttons and discover exciting wild animal noises. Designed with sturdy tabbed pages, it promotes sensory learning and fine motor development."
    ),
    457868: (
        "A realistic training potty designed with real-life toilet styling to build toddler confidence during potty training.",
        "The Baby Einstein My Size Potty features a comfortable ergonomic design that mirrors an adult toilet to encourage successful potty habits. With a removable bowl for easy cleaning, it makes the transition to independent toilet use simple and reassuring."
    ),
    475166004: (
        "A chewy banana energy bar coated in smooth milk chocolate with a delightful cocoa crunch.",
        "The Truffle Lady Cocoa Crunch & Banana Milk Choc Coated Banana Energy Bar 40g combines real fruit energy with creamy milk chocolate and crisp cereal bits. Satisfying and naturally energising, it makes a wholesome midday snack or pre-exercise fuel."
    ),
    38754: (
        "An alcohol-free deodorant stick providing reliable odour protection infused with the signature aquatic woody scent of L'Eau d'Issey.",
        "Issey Pour Homme Deodorant Stick 75g glides on smoothly to ensure all-day underarm freshness without skin irritation. Delicately scented with yuzu, spices, and cedarwood, it keeps you confidently dry and subtly fragranced."
    ),
    29396: (
        "Naturally gluten-free brown rice flour milled from whole grain brown rice for versatile wholesome baking.",
        "Health Connection Rice Flour Brown 500g is a nutritious whole-grain flour rich in dietary fibre and minerals. Perfect for gluten-free breads, pancakes, and pastry baking, it imparts a pleasant mild flavor and balanced texture."
    ),
    207191002: (
        "Delicious artisan chocolate squares infused with fresh peppermint oil and completely free from added sugar.",
        "Caring Candies Fresh Mint Chocolate 50g delivers rich cocoa indulgence paired with a cool burst of natural mint. Sweetened with teeth-friendly, non-spiking alternatives, it is suitable for diabetics and low-carb lifestyles."
    ),
    61902: (
        "Pure buffered vitamin C tablets formulated to strengthen immune defenses and provide daily antioxidant protection.",
        "Bioter Health Vitamin C Tablets 30 Pack delivers essential vitamin C to help reduce the duration and severity of seasonal colds. Gentle on the stomach, it supports collagen synthesis, skin health, and active immune system resilience."
    ),
    47383: (
        "Homeopathic tablets formulated according to traditional principles to support healthy skin pigmentation.",
        "Natura Pigment Tablets 150 Pack is a gentle homeopathic remedy designed to assist in rebalancing irregular skin discoloration and blemishes. Crafted with traditional mineral and plant actives, it promotes internal harmony and balanced skin vitality."
    ),
    96471: (
        "A collagen-infused sheet face mask that deeply hydrates, plumps, and improves the elasticity of tired skin.",
        "Skin Republic Collagen Infusion Face Mask 25ml saturates skin with marine collagen, elastin, and vitamin E to restore youthful firmness. Designed for close facial contouring, it reduces visible fine lines and reveals a smoother, glowing complexion."
    ),
    470749007: (
        "A hydrating sheer lipstick that glazes lips with a luscious peach tea tint and long-lasting moisture.",
        "Passion Pro Hydro Hero Lipstick Peach Tea combines the comfort of a lip balm with the luminous shine of a gloss. Packed with nourishing plant oils, it keeps lips soft, supple, and beautifully tinted throughout the day."
    ),
    157034: (
        "A high-gloss gel-finish top coat that extends manicure wear and creates a plump, salon-quality shine without UV lamps.",
        "Mavala Top Coat Gel Finish 10ml adds a protective, ultra-glossy dome over your favourite nail polish to resist chipping and peeling. Quick-drying and crystal clear, it replicates professional gel polish brilliance at home."
    ),
    482022: (
        "A light, antioxidant-rich hydrating facial serum infused with pure rooibos extract to replenish skin moisture.",
        "African Extracts Rooibos Classic Hydrating Serum delivers intensive moisture and environmental defense to thirsty skin. Enriched with natural antioxidants, it absorbs effortlessly to leave the face feeling smooth, soothed, and revitalised."
    ),
    307344: (
        "A breathable, waterproof cot bumper cover designed to protect baby bedding and ensure hygienic nursery sleep.",
        "The Snuggletime Bumper Healthtex Cover provides a protective barrier against moisture, dust mites, and stains for standard cot bumpers. Made from breathable, allergy-friendly Healthtex fabric, it promotes a clean, healthy sleeping environment for your baby."
    ),
    475402002: (
        "A powerhouse intra-workout powder delivering 8000mg of full-spectrum BCAAs and EAAs in refreshing blue raspberry.",
        "Universal Animal BCAA EAA 8000 Blue Raspberry 300g fuels intra-workout muscular endurance and accelerates post-training recovery. Providing essential amino acids and hydration electrolytes, it optimizes muscle protein synthesis during demanding gym sessions."
    ),
    119126: (
        "An aromatic seasoning blend of savory herbs, dried vegetables, and pure salt to enhance everyday cooking.",
        "Natural Herbs And Spices Veg & Savoury Salt Seasoning 75g brings out rich culinary depth in roast vegetables, soups, and stews. Blended without artificial flavorings, it is an essential pantry seasoning for wholesome, flavourful meals."
    ),
    94690: (
        "Pure, whole-grain gluten-free rolled oats harvested from Scottish fields for a warm, hearty breakfast porridge.",
        "Nairns Porridge Oats Gluten Free 450g delivers clean, slow-releasing complex carbohydrates packed with soluble beta-glucan fibre. Certified gluten-free, it creates creamy, wholesome porridge to keep you comfortably satisfied all morning."
    ),
    454199: (
        "An opulent oriental woody eau de parfum blending rich smoky oud wood with refined spices and dark amber.",
        "Ralph Lauren Polo Oud Eau De Parfum 125ml represents the epitome of sophistication and nocturnal charisma. Highlighting rare agarwood complemented by cinnamon, clary sage, and warm incense, it leaves an unforgettable, regal impression."
    ),
    448374002: (
        "A premium microfiltered whey protein powder delivering 24g of protein with an indulgent churros flavour.",
        "MuscleTech Nitro Tech 100% Whey Gold Churros provides ultra-pure, fast-absorbing whey peptides and isolate to support lean muscle growth. Enhanced with essential BCAAs, it mixes smoothly into a delicious shake for rapid workout recovery."
    ),
    448396002: (
        "A premium microfiltered whey protein powder delivering 24g of protein with an indulgent churros flavour.",
        "MuscleTech Nitro Tech 100% Whey Gold Churros provides ultra-pure, fast-absorbing whey peptides and isolate to support lean muscle growth. Enhanced with essential BCAAs, it mixes smoothly into a delicious shake for rapid workout recovery."
    ),
    32330: (
        "Energising effervescent granules formulated with active B-complex vitamins and ginseng for peak daily vitality.",
        "Turbovite Excel Effervescent Granules 20 x 8g provides rapid mental and physical energy support to combat everyday fatigue and stress. Simply dissolve one sachet in water for a refreshing, fast-acting nutritional boost."
    ),
    336624002: (
        "An advanced dual-source isotonic energy gel delivering 40g of fast-acting carbohydrates in strawberry lime flavour.",
        "SiS Beta Fuel Gel Strawberry and Lime 40g optimizes carbohydrate oxidation and minimizes gastrointestinal discomfort during long endurance sessions. Delivering an enhanced 1:0.8 maltodextrin-to-fructose ratio, it powers peak athletic performance."
    ),
    150148: (
        "A gentle, minimally processed white tea rich in natural polyphenols and delicate floral undertones.",
        "Eve's White Tea 20's offers a smooth, subtly sweet tea experience harvested from tender young tea buds. Naturally low in caffeine and high in antioxidants, it makes a tranquil and rejuvenating brew for any time of day."
    ),
    80725: (
        "Essential daily vitamin D3 capsules providing 500 IU of cholecalciferol to support bone density and immunity.",
        "Biogen Vitamin D3 500 IU 120 Capsules helps maintain optimal calcium absorption and reinforces overall immune system defense. Easily swallowed, it offers daily nutritional assurance for strong teeth, bones, and muscular function."
    ),
    470077: (
        "A complete skincare and body care collection featuring cult-favourite active formulations for radiant skin.",
        "The Ordinary Face And Body Set brings together targeted science-led skincare essentials to cleanse, hydrate, and refine skin texture. Formulated with clinical-grade actives, it provides comprehensive, minimalist care from head to toe."
    ),
    449128: (
        "Vibrant neon stick-on nail polish strips that deliver instant, salon-look nail art with zero drying time.",
        "Catrice Neon Blast Nail Polish Strips 020 Neon Thunder offers bold, electrifying neon nail effects that apply easily and adhere smoothly to natural nails. Long-lasting and mess-free, they give you an edgy, statement manicure in seconds."
    ),
    450464: (
        "An indulgent pampering bath gift set featuring luxurious moonlight fig body wash, bath cream, and lotion.",
        "The Baylis & Harding Moonlight Fig Luxury Bathing Essentials Gift Set 800ml envelopes the body in rich, fruity aromas of lush fig and warm vanilla. Elegantly boxed, it makes the perfect self-care treat or festive gift for someone special."
    ),
    458532: (
        "A rich curl-defining cream formulated to lock in moisture, prevent shrinkage, and enhance natural curl bounce.",
        "Vida Curls Conditioning Curling Cream 250ml deeply nourishes curly and coily hair textures with rich botanical emollients. Formulated to tame frizz and define coil patterns, it leaves curls feeling touchably soft, glossy, and defined."
    ),
    472089002: (
        "A weightless leave-in conditioner spray designed to restore hydration, detangle, and protect hair from daily styling.",
        "MONDAY Haircare Moisture Leave-In Conditioner 150ml delivers gentle, all-day hydration for dry and stressed hair strands. Formulated with nutrient-rich ingredients like coconut oil and rice protein, it leaves hair effortlessly soft, shiny, and frizz-free."
    ),
    # 12 remaining items
    170959003: (
        "Traditional South African twice-baked rusks enriched with wholesome dried fruit pieces for morning dipping.",
        "Alette's Rusks Fruit Mix Rusks 450g are baked following classic home recipes and packed with sweet mixed dried fruit. Perfect for dipping into coffee or tea, they deliver a satisfying, hearty crunch with every bite."
    ),
    469886: (
        "An invigorating, mood-boosting body fragrance mist designed for an instant burst of radiant freshness.",
        "Adidas Vibes Happy Feels Body Mist 236ml features an uplifting scent profile designed to evoke positive energy and everyday freshness. Light and refreshing, it can be generously spritzed over the body after a workout or throughout the day."
    ),
    184304: (
        "A complete newborn feeding starter set containing anti-colic baby bottles, teats, and essential cleaning tools.",
        "The Tommee Tippee Closer to Nature Neutral Newborn Starter Set 9 Piece includes award-winning breast-like bottles and teats designed for smooth transitions between breast and bottle. Gentle on delicate tummies, it equips new parents with essential nursery feeding tools."
    ),
    206531002: (
        "A specialized endurance fuel providing sustained energy from complex carbohydrates, protein, and healthy fats.",
        "Hammer Perpetuem Chocolate 16 Servings is scientifically formulated to satisfy nutritional requirements during workouts lasting longer than two hours. With a rich chocolate flavour, it supports steady glycogen replenishment and minimizes muscle tissue breakdown."
    ),
    125145: (
        "An instant, lump-free thickening powder formulated to safely modify the consistency of drinks and puréed foods.",
        "Nutricia Nutilis Powder 300g is designed for individuals with swallowing difficulties (dysphagia). It rapidly thickens hot and cold liquids without altering taste or appearance, helping ensure safe and comfortable hydration."
    ),
    446979: (
        "A brightening daily face moisturiser infused with vitamin C to boost skin radiance and even skin tone.",
        "Glow Hub Vitamin C Moisturiser delivers a surge of lightweight hydration while targeting dullness and dark spots. Formulated with energising vitamin C and nourishing botanicals, it leaves your complexion looking visibly luminous, plump, and healthy."
    ),
    438047002: (
        "A high-performance training powder combining micronized creatine monohydrate with betaine in tropical punch flavour.",
        "Biogen Creatine + Betaine 300g Tropical Punch supports muscle strength, explosive power, and cellular hydration during high-intensity training. Formulated for quick solubility and rapid absorption, it helps athletes break through training plateaus."
    ),
    61444: (
        "A classic South African snack mix of crunchy roasted salted peanuts and juicy, sweet seedless raisins.",
        "SAFARI Salted Peanuts & Raisins 150g offers the perfect balance of savory and sweet flavors in every handful. Naturally high in plant-based energy and dietary fibre, it makes a convenient, wholesome on-the-go snack."
    ),
    821002: (
        "An all-in-one ultra lean gainer shake formulated with quality protein, creatine, and carbohydrates in chocolate flavour.",
        "USN Chocolate Flavour Fast Grow Anabol gH All-in-One Ultra Lean Gainer 1kg is engineered to accelerate muscular recovery and promote lean mass development. Enriched with essential BCAAs and test-potentiating nutrients, it powers serious fitness gains."
    ),
    331878: (
        "A targeted post-blemish corrective cream formulated to fade post-acne marks and smooth skin texture.",
        "Nutriwomen Acne Solutions Clear Skin Post Acne Scar Cream 50ml accelerates cellular renewal to diminish dark blemishes and red scarring left behind by breakouts. Soothing and non-greasy, it restores clarity and smoothness to troubled skin."
    ),
    388853: (
        "A radiant floral aquatic eau de toilette blending delicate magnolia petals with pure water-kissed notes.",
        "Issey Miyake L'Eau D'Issey Eau & Magnolia Eau De Toilette 100ml reveals an ethereal harmony of soft blooming magnolia, neroli, and velvety sandalwood. Luminous and serene, it celebrates minimalist elegance inspired by the purity of water."
    ),
    464468: (
        "An aromatic woody eau de toilette for men combining crisp citrus freshness with warm spicy undertones.",
        "Kappa Men Black Eau De Toilette 60ml delivers an energetic, confident masculine scent tailored for daily wear and active lifestyles. Featuring a modern blend of bergamot, pepper, and cedarwood, it leaves an invigorating, sporty impression."
    )
}

print(f"Total mapped descriptions: {len(DESCRIPTIONS)}")
