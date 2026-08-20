import anthropic

class Recommender:
    def __init__(self, config, storage):
        self.config = config
        self.storage = storage
        self.client = anthropic.Anthropic(api_key=config['ANTHROPIC_API_KEY'])

    def get_patch_stats(self):
        row = self.storage.conn.execute("""
            SELECT patch, set_number FROM raw_matches 
            ORDER BY game_datetime DESC 
            LIMIT 1
        """).fetchone()
        patch = row[0]
        set_number = row[1]
        set_prefix = f'TFT{set_number}_%'

        traits = self.storage.conn.execute("""
            SELECT trait_name, tier_current, avg_placement, win_rate, sample_size
            FROM patch_trait_stats
            WHERE patch = ?
            AND trait_name LIKE ?
            AND sample_size > 20
            ORDER BY avg_placement ASC
            LIMIT 10
        """, [patch, set_prefix]).fetchall()

        units = self.storage.conn.execute("""
            SELECT character_id, avg_placement, win_rate, sample_size
            FROM patch_unit_stats
            WHERE patch = ?
            AND character_id LIKE ?
            AND character_id NOT LIKE '%PVE%'
            AND character_id NOT LIKE '%Follower%'
            AND character_id NOT LIKE '%Minion%'
            AND sample_size > 20
            ORDER BY avg_placement ASC
            LIMIT 10
        """, [patch, set_prefix]).fetchall()

        return patch, traits, units
    

    def generate_comp_plan(self):
        patch, traits, units = self.get_patch_stats()

        # build traits context
        traits_text = "\n".join([
            f"- {t[0]} (tier {t[1]}): avg placement {t[2]:.2f}, win rate {t[3]:.0%}, sample size {t[4]}"
            for t in traits
        ])

        # build units context
        units_text = "\n".join([
            f"- {u[0]}: avg placement {u[1]:.2f}, win rate {u[2]:.0%}, sample size {u[3]}"
            for u in units
        ])

        print("patch:", patch)
        print("traits:", traits)
        print("units:", units)

        prompt = f"""You are an expert Teamfight Tactics coach. Based on the following patch {patch} statistics from real games, generate a pre-game comp plan for the player.

    Top performing traits this patch:
    {traits_text}

    Top performing units this patch:
    {units_text}

    Generate a comp plan including:
    1. Primary comp to target and why
    2. Key units to prioritise and their ideal items
    3. A backup comp if the primary is contested
    4. General gameplan and power spikes to look for
    """

        response = self.client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text