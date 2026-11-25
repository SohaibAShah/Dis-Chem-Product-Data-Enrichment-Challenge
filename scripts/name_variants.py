"""Variant facts stated explicitly in the product name, for rows whose
variant_attributes were empty in v10. Shade/flavour/fragrance follow template.csv."""

NAME_VARIANTS = {
    # shade
    441743003: {"shade": ["01 Fair"]}, 463609004: {"shade": ["Hopeless Romantic"]},
    467128004: {"shade": ["Dragon Fruit Drip"]}, 167883006: {"shade": ["Peach"]},
    463668003: {"shade": ["Beach Nectar"]}, 441823003: {"shade": ["Intense Red"]},
    463599001: {"shade": ["01 Black"]}, 467169005: {"shade": ["20 Quazy Silver"]},
    441797005: {"shade": ["30 Nude Rose"]}, 188800013: {"shade": ["486 Green"]},
    463746008: {"shade": ["Mango Tango"]}, 449128: {"shade": ["020 Neon Thunder"]},
    476696010: {"shade": ["310N"]}, 441909005: {"shade": ["3 Medium"]},
    289213003: {"shade": ["Serenity"]}, 383086001: {"shade": ["Bubble Bath"]},
    463117002: {"shade": ["030 Light"]}, 468961: {"shade": ["010 Blush Blindness"]},
    154756: {"shade": ["Translucent"]}, 474136003: {"shade": ["13 Military Green"]},
    289186012: {"shade": ["Sophie"]}, 470749007: {"shade": ["Peach Tea"]},
    156869001: {"shade": ["Honey"]}, 441778010: {"shade": ["Nude Beige"]},
    425926003: {"shade": ["Pastels"]}, 438853002: {"shade": ["Medium"]},
    # flavour
    475402002: {"flavour": ["Blue Raspberry"]}, 448396002: {"flavour": ["Churros"]},
    201683003: {"flavour": ["Multifruit"]}, 336624002: {"flavour": ["Strawberry and Lime"]},
    427462004: {"flavour": ["Honey Macadamia"]}, 474773004: {"flavour": ["Cafe Mocha"]},
    454701002: {"flavour": ["Cookies"]}, 431600005: {"flavour": ["Honey & Mustard"]},
    449284: {"flavour": ["Cherry"]}, 102237: {"flavour": ["Wasabi"]},
    332704002: {"flavour": ["Original"]}, 153964003: {"flavour": ["Fennel"]},
    412988003: {"flavour": ["Spinach"]}, 200366: {"flavour": ["Cinnamon & Green Tea"]},
    # fragrance
    469886: {"fragrance": ["Happy Feels"]}, 471124003: {"fragrance": ["Happy Feels"]},
    332490002: {"fragrance": ["Green Tea"]}, 206902005: {"fragrance": ["Lime"]},
    59663: {"fragrance": ["Sage"]}, 324734002: {"fragrance": ["Fragrance Free"]},
    468270: {"fragrance": ["Sexy Chamallow"]}, 388853: {"fragrance": ["Eau & Magnolia"]},
    474326: {"fragrance": ["Musc Santal"]}, 177165: {"fragrance": ["Bleu Noir"]},
    454199: {"fragrance": ["Oud"]},
}
