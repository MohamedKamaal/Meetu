class CacheKeys:
    
    @staticmethod
    def availability_slots(host_id):
        return f"host:{host_id}:availability_slots"

    @staticmethod
    def weekly_available(host_id):
        return f"host:{host_id}:weekly_available"

    @staticmethod
    def calendars(host_id):
        return f"host:{host_id}:calendars"

    @staticmethod
    def busy_times(host_id):
        return f"host:{host_id}:busy_times"