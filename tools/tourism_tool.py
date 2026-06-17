class TourismTool:
    def __init__(self):
        self.mock_data = {
            'goa': {
                'attractions': ['Fort Aguada', 'Basilica of Bom Jesus', 'Dudhsagar Falls', 'Spice Plantations'],
                'activities': ['Beach walks', 'Temple visits', 'Heritage tours', 'Casino cruises', 'Water sports (seasonal)'],
                'june_recommendations': ['Fort visits', 'Cafes', 'Spice plantations', 'Old Goa churches'],
                'june_avoid': ['Parasailing', 'Jet Ski', 'Scuba diving', 'Beach water sports']
            }
        }

    def get_recommendations(self, destination: str, travel_dates: str, travel_style: str) -> dict:
        dest_key = destination.lower()
        if dest_key not in self.mock_data:
            # Generic fallback
            return {
                'attractions': [f'{destination} City Center', f'{destination} Museum', f'{destination} Park'],
                'activities': ['City tour', 'Local food tasting', 'Cultural show'],
                'recommendations': ['Explore main attractions'],
                'avoid': []
            }

        data = self.mock_data[dest_key]
        result = {
            'attractions': data['attractions'],
            'activities': data['activities']
        }

        # Add seasonal filters if applicable
        if 'june' in travel_dates.lower():
            result['recommendations'] = data['june_recommendations']
            result['avoid'] = data['june_avoid']
        else:
            result['recommendations'] = data['activities'][:3]
            result['avoid'] = []

        return result