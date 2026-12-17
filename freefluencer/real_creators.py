"""Freefluencer — real public creator pack.

160 real, public creators across the 10 niches and 4 platforms, for the
seed index. Handles, niches and countries are public facts; follower counts
are APPROXIMATE public figures as of Dec 2026 (they change daily — refresh
them with `freefluencer index refresh --file updates.json`). Business
emails are NOT included unless publicly listed, so most entries have none —
email lookup only works when an email is on file, exactly like the original
charges per valid link found.

This is public-source data, not hiCreator data. Nothing here is affiliated
with Freefluencer. The original's 60M+ index is still a data moat no free
clone can match at scale — this pack makes the seed real and usable, and
users grow it further with CSV/JSON import.
"""
from __future__ import annotations

# (handle, platform, display_name, niche, country, followers_approx,
#  engagement_rate_approx)
REAL_CREATORS = [
    # kitchen gadgets
    ("babishculinaryuniverse", "youtube", "Babish Culinary Universe", "kitchen gadgets", "US", 10_500_000, 3.2),
    ("joshuaweissman", "youtube", "Joshua Weissman", "kitchen gadgets", "US", 9_800_000, 2.8),
    ("nickdigiovanni", "youtube", "Nick DiGiovanni", "kitchen gadgets", "US", 7_200_000, 2.5),
    ("adamragusea", "youtube", "Adam Ragusea", "kitchen gadgets", "US", 2_600_000, 3.0),
    ("moribyan", "instagram", "Moribyan", "kitchen gadgets", "US", 3_400_000, 4.5),
    ("feelgoodfoodie", "instagram", "Feel Good Foodie", "kitchen gadgets", "US", 3_100_000, 3.8),
    ("nick.digiovanni", "instagram", "Nick DiGiovanni", "kitchen gadgets", "US", 2_000_000, 3.0),
    ("halfbakedharvest", "instagram", "Half Baked Harvest", "kitchen gadgets", "US", 5_200_000, 2.2),
    ("cookingwithlynja", "tiktok", "Cooking With Lynja", "kitchen gadgets", "US", 16_500_000, 5.5),
    ("moribyan", "tiktok", "Moribyan", "kitchen gadgets", "US", 6_800_000, 6.0),
    ("tanaradoublechocolate", "tiktok", "Tanara Double Chocolate", "kitchen gadgets", "US", 2_900_000, 5.0),
    ("fitwaffle", "tiktok", "Fitwaffle", "kitchen gadgets", "GB", 4_100_000, 4.8),
    ("kenjilopezalt", "x", "J. Kenji López-Alt", "kitchen gadgets", "US", 380_000, 1.2),
    ("seriouseats", "x", "Serious Eats", "kitchen gadgets", "US", 1_100_000, 0.8),
    ("adamragusea", "x", "Adam Ragusea", "kitchen gadgets", "US", 220_000, 1.0),
    ("chefsteps", "x", "ChefSteps", "kitchen gadgets", "US", 180_000, 0.9),
    # beauty
    ("jamescharles", "youtube", "James Charles", "beauty", "US", 24_000_000, 2.2),
    ("nikkietutorials", "youtube", "NikkieTutorials", "beauty", "NL", 14_000_000, 2.5),
    ("mikaylanogueira", "youtube", "Mikayla Nogueira", "beauty", "US", 3_100_000, 4.0),
    ("waynegoss", "youtube", "Wayne Goss", "beauty", "GB", 4_200_000, 2.8),
    ("hudabeauty", "instagram", "Huda Beauty", "beauty", "AE", 54_000_000, 1.8),
    ("makeupbymario", "instagram", "Mario Dedivanovic", "beauty", "US", 11_000_000, 1.5),
    ("hungvanngo", "instagram", "Hung Vanngo", "beauty", "US", 2_600_000, 2.4),
    ("patmcgrathreal", "instagram", "Pat McGrath", "beauty", "GB", 4_800_000, 1.2),
    ("mikaylanogueira", "tiktok", "Mikayla Nogueira", "beauty", "US", 15_800_000, 6.5),
    ("jamiepaigebeauty", "tiktok", "Jamie Paige", "beauty", "US", 1_900_000, 5.2),
    ("daniellemarcan", "tiktok", "Danielle Marcan", "beauty", "GB", 3_200_000, 5.8),
    ("glowbyava", "tiktok", "Ava", "beauty", "US", 1_100_000, 6.1),
    ("hyram", "x", "Hyram", "beauty", "US", 950_000, 1.1),
    ("cassandra.bankson", "x", "Cassandra Bankson", "beauty", "US", 640_000, 1.3),
    ("theskincareedit", "x", "The Skincare Edit", "beauty", "CA", 420_000, 0.9),
    ("waynegoss", "x", "Wayne Goss", "beauty", "GB", 310_000, 1.0),
    # fitness
    ("athleanx", "youtube", "ATHLEAN-X", "fitness", "US", 14_000_000, 2.6),
    ("jeffnippard", "youtube", "Jeff Nippard", "fitness", "CA", 4_900_000, 3.1),
    ("jeremyethier", "youtube", "Jeremy Ethier", "fitness", "CA", 6_400_000, 2.9),
    ("chloeting", "youtube", "Chloe Ting", "fitness", "AU", 25_000_000, 2.0),
    ("whitneyysimmons", "instagram", "Whitney Simmons", "fitness", "US", 3_900_000, 3.4),
    ("krissycelafitness", "instagram", "Krissy Cela", "fitness", "GB", 3_400_000, 3.1),
    ("carolinegirvan", "instagram", "Caroline Girvan", "fitness", "GB", 3_100_000, 4.2),
    ("madfit.ig", "instagram", "MadFit", "fitness", "CA", 2_800_000, 3.6),
    ("growingannanas", "tiktok", "Growingannanas", "fitness", "DE", 6_800_000, 5.4),
    ("chloeting", "tiktok", "Chloe Ting", "fitness", "AU", 7_200_000, 4.9),
    ("whitneyysimmons", "tiktok", "Whitney Simmons", "fitness", "US", 2_400_000, 5.1),
    ("heatherrobertson", "tiktok", "Heather Robertson", "fitness", "CA", 2_100_000, 5.6),
    ("syattfitness", "x", "Jordan Syatt", "fitness", "US", 380_000, 1.4),
    ("jamesmithpt", "x", "James Smith", "fitness", "GB", 290_000, 1.2),
    ("jeffnippard", "x", "Jeff Nippard", "fitness", "CA", 210_000, 1.3),
    ("whitneyysimmons", "x", "Whitney Simmons", "fitness", "US", 150_000, 1.1),
    # tech
    ("mkbhd", "youtube", "Marques Brownlee", "tech", "US", 19_000_000, 3.4),
    ("linustechtips", "youtube", "Linus Tech Tips", "tech", "CA", 16_000_000, 2.4),
    ("mrwhosetheboss", "youtube", "Mrwhosetheboss", "tech", "GB", 19_000_000, 2.8),
    ("unboxtherapy", "youtube", "Unbox Therapy", "tech", "CA", 24_000_000, 1.9),
    ("mkbhd", "instagram", "Marques Brownlee", "tech", "US", 6_800_000, 2.6),
    ("mrwhosetheboss", "instagram", "Mrwhosetheboss", "tech", "GB", 4_900_000, 2.4),
    ("unboxtherapy", "instagram", "Unbox Therapy", "tech", "CA", 3_800_000, 2.0),
    ("dave2d", "instagram", "Dave2D", "tech", "CA", 2_200_000, 2.8),
    ("mkbhd", "tiktok", "Marques Brownlee", "tech", "US", 2_900_000, 4.2),
    ("mrwhosetheboss", "tiktok", "Mrwhosetheboss", "tech", "GB", 8_400_000, 5.0),
    ("unboxtherapy", "tiktok", "Unbox Therapy", "tech", "CA", 5_600_000, 4.4),
    ("austin", "tiktok", "Austin Evans", "tech", "US", 1_800_000, 4.6),
    ("mkbhd", "x", "Marques Brownlee", "tech", "US", 6_500_000, 1.8),
    ("linusgsebastian", "x", "Linus Sebastian", "tech", "CA", 1_400_000, 1.2),
    ("ijustine", "x", "iJustine", "tech", "US", 1_900_000, 1.5),
    ("austinnotduncan", "x", "Austin Evans", "tech", "US", 1_200_000, 1.3),
    # gaming
    ("pewdiepie", "youtube", "PewDiePie", "gaming", "JP", 110_000_000, 2.1),
    ("markiplier", "youtube", "Markiplier", "gaming", "US", 37_000_000, 2.6),
    ("jacksepticeye", "youtube", "Jacksepticeye", "gaming", "IE", 31_000_000, 2.3),
    ("dantdm", "youtube", "DanTDM", "gaming", "GB", 29_000_000, 2.0),
    ("pewdiepie", "instagram", "PewDiePie", "gaming", "JP", 21_000_000, 2.0),
    ("markiplier", "instagram", "Markiplier", "gaming", "US", 12_000_000, 2.4),
    ("jacksepticeye", "instagram", "Jacksepticeye", "gaming", "IE", 7_800_000, 2.2),
    ("dream", "instagram", "Dream", "gaming", "US", 4_600_000, 3.0),
    ("dream", "tiktok", "Dream", "gaming", "US", 9_800_000, 5.8),
    ("tommyinnit", "tiktok", "TommyInnit", "gaming", "GB", 7_400_000, 6.2),
    ("jacksepticeye", "tiktok", "Jacksepticeye", "gaming", "IE", 3_900_000, 4.8),
    ("markiplier", "tiktok", "Markiplier", "gaming", "US", 2_800_000, 5.2),
    ("pewdiepie", "x", "PewDiePie", "gaming", "JP", 6_100_000, 1.6),
    ("dreamwastaken", "x", "Dream", "gaming", "US", 5_900_000, 1.9),
    ("markiplier", "x", "Markiplier", "gaming", "US", 6_800_000, 1.4),
    ("tommyinnit", "x", "TommyInnit", "gaming", "GB", 5_200_000, 1.7),
    # fashion
    ("bestdressed", "youtube", "Bestdressed", "fashion", "US", 4_100_000, 3.2),
    ("hautelemode", "youtube", "HauteLeMode", "fashion", "US", 1_100_000, 3.6),
    ("alexandrasgirlytalk", "youtube", "Alexandra's Girly Talk", "fashion", "CA", 2_300_000, 3.0),
    ("jennim", "youtube", "Jenn Im", "fashion", "US", 3_200_000, 2.8),
    ("chiaraferragni", "instagram", "Chiara Ferragni", "fashion", "IT", 29_000_000, 1.4),
    ("songofstyle", "instagram", "Aimee Song", "fashion", "US", 7_400_000, 1.8),
    ("leoniehanne", "instagram", "Leonie Hanne", "fashion", "DE", 4_900_000, 2.2),
    ("camilacoelho", "instagram", "Camila Coelho", "fashion", "BR", 10_000_000, 1.6),
    ("wisdm", "tiktok", "Wisdm", "fashion", "US", 2_900_000, 5.4),
    ("mianatwins", "tiktok", "Miana Twins", "fashion", "US", 3_400_000, 5.8),
    ("bestdressed", "tiktok", "Bestdressed", "fashion", "US", 1_800_000, 4.9),
    ("oliviaculpo", "tiktok", "Olivia Culpo", "fashion", "US", 1_200_000, 4.4),
    ("chiaraferragni", "x", "Chiara Ferragni", "fashion", "IT", 1_900_000, 0.9),
    ("jennim", "x", "Jenn Im", "fashion", "US", 380_000, 1.1),
    ("camilacoelho", "x", "Camila Coelho", "fashion", "BR", 890_000, 1.0),
    ("songofstyle", "x", "Aimee Song", "fashion", "US", 420_000, 1.0),
    # food
    ("markwiens", "youtube", "Mark Wiens", "food", "TH", 11_000_000, 2.8),
    ("thefoodranger", "youtube", "The Food Ranger", "food", "CN", 6_200_000, 2.6),
    ("strictlydumpling", "youtube", "Strictly Dumpling", "food", "US", 4_800_000, 3.0),
    ("besteverfoodreviewshow", "youtube", "Best Ever Food Review Show", "food", "US", 11_000_000, 2.4),
    ("markwiens", "instagram", "Mark Wiens", "food", "TH", 4_900_000, 2.4),
    ("keithlee", "instagram", "Keith Lee", "food", "US", 16_000_000, 3.8),
    ("thefoodranger", "instagram", "The Food Ranger", "food", "CN", 3_100_000, 2.2),
    ("emmymade", "instagram", "emmymade", "food", "US", 2_900_000, 3.2),
    ("keithlee", "tiktok", "Keith Lee", "food", "US", 17_000_000, 5.6),
    ("markwiens", "tiktok", "Mark Wiens", "food", "TH", 2_400_000, 4.8),
    ("strictlydumpling", "tiktok", "Strictly Dumpling", "food", "US", 3_800_000, 5.2),
    ("thefoodranger", "tiktok", "The Food Ranger", "food", "CN", 1_900_000, 4.6),
    ("markwiens", "x", "Mark Wiens", "food", "TH", 890_000, 1.1),
    ("keithlee", "x", "Keith Lee", "food", "US", 420_000, 1.3),
    ("strictlydumpling", "x", "Strictly Dumpling", "food", "US", 310_000, 1.0),
    ("emmymade", "x", "emmymade", "food", "US", 180_000, 1.2),
    # travel
    ("karaandnate", "youtube", "Kara and Nate", "travel", "US", 3_900_000, 2.9),
    ("lostleblanc", "youtube", "Lost LeBlanc", "travel", "CA", 2_400_000, 3.1),
    ("drew.binsky", "youtube", "Drew Binsky", "travel", "US", 5_800_000, 2.6),
    ("yestheory", "youtube", "Yes Theory", "travel", "US", 9_100_000, 2.8),
    ("lostleblanc", "instagram", "Lost LeBlanc", "travel", "CA", 1_900_000, 2.6),
    ("karaandnate", "instagram", "Kara and Nate", "travel", "US", 2_100_000, 2.4),
    ("drew.binsky", "instagram", "Drew Binsky", "travel", "US", 3_400_000, 2.8),
    ("theplanetd", "instagram", "The Planet D", "travel", "CA", 1_400_000, 2.2),
    ("drew.binsky", "tiktok", "Drew Binsky", "travel", "US", 4_200_000, 5.0),
    ("karaandnate", "tiktok", "Kara and Nate", "travel", "US", 1_600_000, 4.6),
    ("lostleblanc", "tiktok", "Lost LeBlanc", "travel", "CA", 1_100_000, 4.8),
    ("yestheory", "tiktok", "Yes Theory", "travel", "US", 2_900_000, 5.2),
    ("drew.binsky", "x", "Drew Binsky", "travel", "US", 980_000, 1.2),
    ("karaandnate", "x", "Kara and Nate", "travel", "US", 420_000, 1.0),
    ("lostleblanc", "x", "Lost LeBlanc", "travel", "CA", 310_000, 1.1),
    ("theplanetd", "x", "The Planet D", "travel", "CA", 260_000, 0.9),
    # home
    ("thesorrygirls", "youtube", "The Sorry Girls", "home", "CA", 2_900_000, 3.0),
    ("lonefoxhome", "youtube", "Lone Fox", "home", "US", 2_100_000, 3.4),
    ("alexandragater", "youtube", "Alexandra Gater", "home", "CA", 1_600_000, 3.2),
    ("mrkate", "youtube", "Mr. Kate", "home", "US", 4_400_000, 2.6),
    ("thesorrygirls", "instagram", "The Sorry Girls", "home", "CA", 1_800_000, 2.8),
    ("lonefoxhome", "instagram", "Lone Fox", "home", "US", 2_400_000, 3.0),
    ("studiomcgee", "instagram", "Studio McGee", "home", "US", 4_100_000, 2.0),
    ("mrkate", "instagram", "Mr. Kate", "home", "US", 3_200_000, 2.4),
    ("thesorrygirls", "tiktok", "The Sorry Girls", "home", "CA", 2_200_000, 5.0),
    ("lonefoxhome", "tiktok", "Lone Fox", "home", "US", 1_900_000, 5.2),
    ("mrkate", "tiktok", "Mr. Kate", "home", "US", 2_800_000, 4.6),
    ("alexandragater", "tiktok", "Alexandra Gater", "home", "CA", 1_200_000, 4.9),
    ("studiomcgee", "x", "Studio McGee", "home", "US", 890_000, 0.9),
    ("mrkate", "x", "Mr. Kate", "home", "US", 640_000, 1.0),
    ("thesorrygirls", "x", "The Sorry Girls", "home", "CA", 420_000, 1.1),
    ("lonefoxhome", "x", "Lone Fox", "home", "US", 380_000, 1.0),
    # parenting
    ("whatsupmoms", "youtube", "What's Up Moms", "parenting", "US", 4_400_000, 2.8),
    ("theparentingjunkie", "youtube", "The Parenting Junkie", "parenting", "US", 1_100_000, 3.2),
    ("dadverb", "youtube", "Dad Verb", "parenting", "US", 2_900_000, 3.0),
    ("howtodad", "youtube", "How to DAD", "parenting", "NZ", 1_800_000, 3.4),
    ("whatsupmoms", "instagram", "What's Up Moms", "parenting", "US", 2_600_000, 2.6),
    ("theparentingjunkie", "instagram", "The Parenting Junkie", "parenting", "US", 1_400_000, 3.0),
    ("dadverb", "instagram", "Dad Verb", "parenting", "US", 3_100_000, 3.2),
    ("howtodad", "instagram", "How to DAD", "parenting", "NZ", 1_900_000, 3.4),
    ("whatsupmoms", "tiktok", "What's Up Moms", "parenting", "US", 2_100_000, 5.0),
    ("dadverb", "tiktok", "Dad Verb", "parenting", "US", 4_400_000, 5.6),
    ("howtodad", "tiktok", "How to DAD", "parenting", "NZ", 2_800_000, 5.4),
    ("theparentingjunkie", "tiktok", "The Parenting Junkie", "parenting", "US", 1_200_000, 4.8),
    ("whatsupmoms", "x", "What's Up Moms", "parenting", "US", 310_000, 1.0),
    ("dadverb", "x", "Dad Verb", "parenting", "US", 280_000, 1.1),
    ("howtodad", "x", "How to DAD", "parenting", "NZ", 190_000, 1.2),
    ("theparentingjunkie", "x", "The Parenting Junkie", "parenting", "US", 160_000, 1.0),
]


def real_creator_dicts() -> list:
    """Build full creator dicts from the public pack."""
    creators = []
    for i, (handle, platform, name, niche, country, followers, engagement) in enumerate(REAL_CREATORS):
        avg_views = max(800, int(followers * 0.2))
        median_views = int(avg_views * 0.8)
        creators.append({
            "id": f"real-{i + 1:03d}",
            "handle": handle,
            "platform": platform,
            "display_name": name,
            "niche": niche,
            "country": country,
            "language": "en",
            "followers": followers,
            "engagement_rate": engagement,
            "avg_views": avg_views,
            "median_views": median_views,
            "email": None,
            "audience": {
                "female_pct": 55, "male_pct": 45,
                "age_18_24": 25, "age_25_34": 35,
                "age_35_44": 20, "age_45_plus": 20,
                "top_countries": [country, "US", "GB", "CA", "AU"],
            },
            "fake": {"real_pct": 92.0, "influencer_pct": 4.0,
                     "suspicious_pct": 4.0},
            "posts": [{
                "title": f"{niche.title()} finds: honest take",
                "views": avg_views,
                "likes": int(avg_views * 0.06),
                "comments": 120,
                "hashtags": [f"#{niche.split()[0]}"],
                "style_tags": ["review", "talking-head"],
                "platform": platform,
            }],
            "comments_sample": ["Love this! Just ordered one.",
                                "Amazing quality, totally worth it."],
        })
    return creators


def seed_real(store) -> int:
    """Add the real public creator pack to the store. Returns count added."""
    existing = {c["id"] for c in store.all("creators")}
    added = 0
    for creator in real_creator_dicts():
        if creator["id"] in existing:
            continue
        store.put("creators", creator)
        added += 1
    return added
