def position_matches_checkin_filter(
    position,
    *,
    enabled: bool,
    not_checked_in: bool,
    list_ids,
) -> bool:
    if not enabled:
        return True

    checkin_list_ids = {checkin.list_id for checkin in position.checkins.all()}
    list_id_set = set(list_ids or ())

    if not_checked_in and not checkin_list_ids:
        return True
    if list_id_set:
        return bool(checkin_list_ids & list_id_set)
    return not not_checked_in and bool(checkin_list_ids)

def position_matches_filters(
    position,
    *,
    product_ids,
    subevent_id,
    subevents_from,
    subevents_to,
    checkin_enabled: bool,
    not_checked_in: bool,
    checkin_list_ids,
) -> bool:
    if product_ids:
        # Buying a selected add-on also selects the attendee it belongs to.
        position_product_ids = {position.product_id}
        position_product_ids.update(addon.product_id for addon in position.addons.all() if not addon.canceled)
        if position_product_ids.isdisjoint(product_ids):
            return False

    if subevent_id and position.subevent_id != subevent_id:
        return False
    if subevents_from and (not position.subevent or position.subevent.date_from < subevents_from):
        return False
    if subevents_to and (not position.subevent or position.subevent.date_from >= subevents_to):
        return False

    return position_matches_checkin_filter(
        position,
        enabled=checkin_enabled,
        not_checked_in=not_checked_in,
        list_ids=checkin_list_ids,
    )
