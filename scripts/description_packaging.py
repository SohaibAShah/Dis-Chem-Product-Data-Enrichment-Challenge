"""Packaging facts stated in each product's own description (rows where v11 had none).
Values: packaging_type (str), packaging_material (list), other (list of attribute dicts)."""

DESCRIPTION_PACKAGING = {
    475565005: {"packaging_type": "Sachet"},      # "30 sachets ... format: powder sachets"
    334582: {"packaging_type": "Bottle"},         # "Packaged in a 30-capsule bottle"
    425910: {"packaging_type": "Bag"},            # "Seal bag once opened"
    427541: {"packaging_type": "Bottle"},         # "comes in a bottle of 90 softgel capsules"
    112703: {"packaging_type": "Bottle"},         # "presented in a soft pink bottle"
    24378: {"packaging_type": "Bottle"},          # "the polished bottle"
    155988003: {"packaging_type": "Pouch"},       # "consume one pouch"
    476931002: {"packaging_type": "Sachet"},      # "Add 1 sachet (36g)"
    412252: {"packaging_type": "Bag"},            # "seal the bag once opened"
    32535: {"packaging_type": "Bag"},             # "fold over inner bag"
    413331: {"packaging_type": "Bottle"},         # "comes in an 828ml bottle"
    432370: {"packaging_type": "Bottle",          # "bottle is made with 20% recycled glass and 100% recycled paper"
             "packaging_material": ["20% recycled glass", "100% recycled paper"]},
    473048: {"packaging_type": "Sachet"},         # "Mix 1 sachet (7.7 g)"
    3210: {"packaging_type": "Bottle"},           # "label/carton/bottle"
    219718: {"packaging_type": "Bottle"},         # "comes in a bottle size of 50ml"
    469530: {"packaging_type": "Bottle"},         # "The bottle is ... reminiscent of ... a champagne glass"
    177165: {"packaging_type": "Bottle"},         # "Presented in a sleek, minimalist bottle"
    456422: {"packaging_type": "Bottle"},         # "housed in an elegant, simple rectangular bottle"
    437130: {"packaging_type": "Bottle"},         # "shake bottle before use"
    463727: {"packaging_type": "Bottle"},         # "includes a full-sized bottle"
    441909005: {"packaging_type": "Bottle",       # "The glass packaging features a dropper"
                "packaging_material": ["Glass"]},
    332490002: {"packaging_type": "Roll-on"},     # "Uncap the roll on bottle"
    225765: {"packaging_type": "Can"},            # "Hold can 15cm away"
    289186012: {"packaging_type": "Tube"},        # "shimmer tube lipgloss"
    156869001: {"packaging_type": "Tube"},        # "comes in an easy-to-squeeze tube"
    463598001: {"packaging_type": "Bottle"},      # "Great gloss in a small bottle"
    476471: {"packaging_type": "Bottle"},         # "Hold the bottle around 30 cm away"
    43741: {"packaging_type": "Bag"},             # "Once opened, seal bag"
    29126: {"packaging_type": "Bottle"},          # dropper insert, screw cap
    155819: {"packaging_type": "Sachet"},         # "100 tablet refill sachets"
    454230: {"other": [{"attribute": "recyclable_packaging", "value": "Yes"}]},  # "packaging is fully recyclable"
    63535: {"other": [{"attribute": "recyclable_packaging", "value": "Yes"}]},   # "The 375g pack is recyclable"
}
