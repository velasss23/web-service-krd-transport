user_states = {}
user_stop_results = {}
user_selected_stops = {}
user_notification_results = {}


def reset_user_state(user_id):
    user_states.pop(user_id, None)
    user_stop_results.pop(user_id, None)
    user_selected_stops.pop(user_id, None)
    user_notification_results.pop(user_id, None)
