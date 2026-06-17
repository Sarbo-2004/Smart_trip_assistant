class DistanceTool:
    def get_travel_times(self, locations: list) -> dict:
        # Mock travel times between Goa locations
        mock_times = {
            ('Fort Aguada', 'Basilica of Bom Jesus'): '30 mins',
            ('Basilica of Bom Jesus', 'Dudhsagar Falls'): '2 hours',
            ('Dudhsagar Falls', 'Spice Plantations'): '45 mins',
            ('Spice Plantations', 'Old Goa'): '20 mins'
        }

        travel_times = {}
        for i in range(len(locations)-1):
            pair = (locations[i], locations[i+1])
            reverse_pair = (locations[i+1], locations[i])
            time = mock_times.get(pair) or mock_times.get(reverse_pair, '15 mins')
            travel_times[f'{locations[i]} to {locations[i+1]}'] = time

        return travel_times

    def optimize_route(self, attractions: list) -> dict:
        # Simple optimization: sort by proximity (mock)
        optimized = attractions[:]  # In real implementation, use TSP or clustering
        return {
            'optimized_route': optimized,
            'travel_times': self.get_travel_times(optimized),
            'total_travel_time': '2 hours 30 mins'  # Mock total
        }