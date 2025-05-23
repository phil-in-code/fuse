""" Endpoints: Documentation

Printable documentation for all the endpoints available via the Fuse SDK.
"""


class Documentation:
    """ Documentation class provides static methods for displaying organized and detailed information
    about various API endpoints of Braze, grouped by categories such as Email, Export Campaigns,
    Export Canvas, Export Custom Events, Export KPIs, and Export Purchases.

    It is structured to handle the display of endpoint descriptions and their respective URLs effectively.
    """

    @staticmethod
    def email() -> None:
        """ The email function displays information about Email endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        EMAIL
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Email endpoints:

        - Email/delete_subscription_state:
            - description: Use this endpoint to delete the subscription state value 
            based on an email address or phone number.
            - url: https://www.braze.com/docs/api/endpoints/email/delete_remove_subscription_state/

        - Email/list_hard_bounces:
            - description: Use this endpoint to pull a list of email addresses that have “hard bounced” 
            your email messages within a certain time frame.
            - url: https://www.braze.com/docs/api/endpoints/email/get_list_hard_bounces/

        - Email/list_subscription_state:
            - description: Use this endpoint to return the subscription state value 
            based on an email address or phone number.
            - url: https://www.braze.com/docs/api/endpoints/email/get_query_by_email_or_phone/

        - Email/list_unsubscribed:
            - description: Use this endpoint to return emails that have unsubscribed 
            during the time period from start_date to end_date.
            - url: https://www.braze.com/docs/api/endpoints/email/get_query_unsubscribed_email_addresses/

        - Email/change_subscription_status:
            - description: Use this endpoint to set the email subscription state for your users.
            - url: https://www.braze.com/docs/api/endpoints/email/post_email_subscription_status/

        - Email/remove_hard_bounce:
            - description: Use this endpoint to remove email addresses from your Braze bounce list 
            and bounce list maintained by your email provider.
            - url: https://www.braze.com/docs/api/endpoints/email/post_remove_hard_bounces/

        - Email/remove_spam:
            - description: Use this endpoint to remove email addresses from your Braze spam list 
            and spam list maintained by your email provider.
            - url: https://www.braze.com/docs/api/endpoints/email/post_remove_spam/

        - Email/blocklist_email:
            - description: Use this endpoint to unsubscribe a user from email and mark them as hard bounced.
            - url: https://www.braze.com/docs/api/endpoints/email/post_blocklist/

        - Email/blacklist_email (legacy):
            - description: Use this endpoint to unsubscribe a user from email and mark them as hard bounced.
            - url: https://www.braze.com/docs/api/endpoints/email/post_blacklist/
            
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def export_campaigns() -> None:
        """ The export_campaigns function displays information about Export-Campaigns endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        EXPORT: CAMPAIGNS
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Export-Campaigns endpoints:

        - Campaign/analytics:
            - description: Use this endpoint to retrieve a daily series of various stats for a campaign over time.
            - url: https://www.braze.com/docs/api/endpoints/export/campaigns/get_campaign_analytics/

        - Campaign/details:
            - description: Use this endpoint to retrieve relevant information on a specified campaign, 
            which can be identified by the campaign_id.
            - url: https://www.braze.com/docs/api/endpoints/export/campaigns/get_campaign_details/

        - Campaign/list:
            - description: 
            - url: Use this endpoint to export a list of campaigns, each of which will include its name, 
            campaign API identifier, whether it is an API campaign, and tags associated with the campaign.

        - Campaign/send:
            - description: Use this endpoint to retrieve a daily series of various stats for a tracked send_id.
            - url: https://www.braze.com/docs/api/endpoints/export/campaigns/get_send_analytics/
            
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def export_canvas() -> None:
        """ The export_canvas function displays information about Export-Canvas endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        EXPORT: CANVAS
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Export-Canvas endpoints:

        - Canvas/analytics:
            - description: Use this endpoint to export time series data for a Canvas.
            - url: https://www.braze.com/docs/api/endpoints/export/canvas/get_canvas_analytics/

        - Canvas/summary:
            - description: Use this endpoint allows to export rollups of time series data for a Canvas, 
            providing a concise summary of Canvas results.
            - url: https://www.braze.com/docs/api/endpoints/export/canvas/get_canvas_analytics_summary/

        - Canvas/details:
            - description: Use this endpoint to export metadata about a Canvas, such as the name, 
            time created, current status, and more.
            - url: https://www.braze.com/docs/api/endpoints/export/canvas/get_canvas_details/

        - Canvas/list:
            - description: Use this endpoint to export a list of Canvases, including the name, 
            Canvas API identifier and associated tags.
            - url: https://www.braze.com/docs/api/endpoints/export/canvas/get_canvases/
            
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def export_custom_events() -> None:
        """ The export_custom_events function displays information about Export-Custom Events endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        EXPORT: CUSTOM EVENTS
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Export-Custom Events endpoints:

        - Custom Event/list:
            - description: Use this endpoint to export a list of custom events that have been recorded for your app. 
            The event names are returned in groups of 250, sorted alphabetically.
            - url: https://www.braze.com/docs/api/endpoints/export/custom_events/get_custom_events/

        - Custom Event/analytics:
            - description: Use this endpoint to retrieve a series of the number of occurrences of a custom event 
            in your app over a designated time period.
            - url: https://www.braze.com/docs/api/endpoints/export/custom_events/get_custom_events_analytics/
            
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def export_kpis() -> None:
        """ The export_kpis function displays information about Export-KPIs endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        EXPORT: KPIs
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Export-KPIs endpoints:

        - KPIs/daily_users:
            - description: Use this endpoint to retrieve a daily series of the total number of new users on each date.
            - url: https://www.braze.com/docs/api/endpoints/export/kpi/get_kpi_daily_new_users_date/

        - KPIs/daily_actives: 
            - description: Use this endpoint to retrieve a daily series of the total number of 
            unique active users on each date.
            - url: https://www.braze.com/docs/api/endpoints/export/kpi/get_kpi_dau_date/

        - KPIs/monthly_actives: 
            - description: Use this endpoint to retrieve a daily series of the total number of 
            unique active users over a 30-day rolling window.
            - url: https://www.braze.com/docs/api/endpoints/export/kpi/get_kpi_mau_30_days/

        - KPIs/app_uninstalls: 
            - description: Use this endpoint to retrieve a daily series of the total number of uninstalls on each date.
            - url: https://www.braze.com/docs/api/endpoints/export/kpi/get_kpi_uninstalls_date/
            
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def export_purchases() -> None:
        """ The export_purchases function displays information about Export-Purchases endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        EXPORT: PURCHASES
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Export-Purchases endpoints:

        - Purchases/list_products:
            - description: Use this endpoint to return a paginated lists of product IDs.
            - url: https://www.braze.com/docs/api/endpoints/export/purchases/get_list_product_id/

        - Purchases/revenue: 
            - description: Use this endpoint to return the total money spent in your app over a time range.
            - url: https://www.braze.com/docs/api/endpoints/export/purchases/get_revenue_series/

        - Purchases/quantity: 
            - description: Use this endpoint to return the total number of purchases in your app over a time range.
            - url: https://www.braze.com/docs/api/endpoints/export/purchases/get_number_of_purchases/#rate-limit
            
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def export_segments() -> None:
        """ The export_segments function displays information about Export-Segments endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        EXPORT: SEGMENTS
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Export-Segments endpoints:

        - Segment/list:
            - description: Use this endpoint to export a list of segments, each of which will include its name, 
            Segment API identifier, and whether it has analytics tracking enabled.
            - url: https://www.braze.com/docs/api/endpoints/export/segments/get_segment/

        - Segment/analytics:
            - description: Use this endpoint to retrieve a daily series of the estimated size of a segment over time.
            - url: https://www.braze.com/docs/api/endpoints/export/segments/get_segment_analytics/

        - Segment/details:
            - description: Use this endpoint to retrieve relevant information on a segment, 
            which can be identified by the segment_id.
            - url: https://www.braze.com/docs/api/endpoints/export/segments/get_segment_details/
            
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def export_sessions() -> None:
        """ The export_sessions function displays information about Export-Sessions endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        EXPORT: SESSIONS
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Export-Sessions endpoints:

        - Sessions/app:
            - description: Use this endpoint to retrieve a series of the number of sessions for your app 
            over a designated time period.
            - url: https://www.braze.com/docs/api/endpoints/export/sessions/get_sessions_analytics/
        
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def export_users() -> None:
        """ The export_users function displays information about Export-Users endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        EXPORT: USERS
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Export-Sessions endpoints:

        - User Data/user_profiles:
            - description: Use this endpoint to export data from any user profile by specifying a user identifier.
            - url: https://www.braze.com/docs/api/endpoints/export/user_data/post_users_identifier/

        - User Data/export_segment:
            - description: Use this endpoint to export all the users within a segment.
            - url: https://www.braze.com/docs/api/endpoints/export/user_data/post_users_segment/

        - User data/export_control_group:
            - description: Use this endpoint to export all users within a Global Control Group.
            - url: https://www.braze.com/docs/api/endpoints/export/user_data/post_users_global_control_group/
            
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def messages_schedule() -> None:
        """ The messages_schedule function displays information about Message-Schedule endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        MESSAGES: SCHEDULE
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Message-Schedule endpoints:
    
        - Schedule/list_upcoming_campaigns:
            - description: Use this endpoint to return a JSON list of information about scheduled campaigns 
            and entry Canvases between now and a designated end_time specified in the request.
            - url: https://www.braze.com/docs/api/endpoints/messaging/schedule_messages/get_messages_scheduled/
            
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def messages_send() -> None:
        """ The messages_send function displays information about Message-Send endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        MESSAGES: SEND
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Message-Send endpoints:

        - Send/create_id:
            - description: Use this endpoint to create send IDs that can be used to send messages 
            and track message performance programmatically, without campaign creation for each send.
            - url: https://www.braze.com/docs/api/endpoints/messaging/send_messages/post_create_send_ids/
        
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def subscription_groups() -> None:
        """ The subscription_groups function displays information about Subscription Groups endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        SUBSCRIPTION GROUPS
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Subscription Groups endpoints:

        - Subscription Groups/status:
            - description: Use this endpoint to get the subscription state of a user in a subscription group.
            - url: https://www.braze.com/docs/api/endpoints/subscription_groups/get_list_user_subscription_group_status/

        - Subscription Groups/list_groups:
            - description: Use this endpoint to list and get the subscription groups of a certain user.
            - url: https://www.braze.com/docs/api/endpoints/subscription_groups/get_list_user_subscription_groups/
            
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def templates() -> None:
        """ The templates function displays information about Templates endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        TEMPLATES
        ----------------------------------------------------------------------------------------------------
        
        Resources related to Template endpoints:

        - Template/list:
            - description: Use this endpoint to get a list of available email templates in your Braze account.
            - url: https://www.braze.com/docs/api/endpoints/templates/email_templates/get_list_email_templates/

        - Template/information:
            - description: Use this endpoint to get information on your email templates.
            - url: https://www.braze.com/docs/api/endpoints/templates/email_templates/get_see_email_template_information/
            
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)

    @staticmethod
    def user_data() -> None:
        """ The user_data function displays information about User Data endpoints."""

        docs = '''
        ----------------------------------------------------------------------------------------------------
        USER DATA
        ----------------------------------------------------------------------------------------------------
        
        Resources related to User-Data endpoints:

        - User Data/Track user:
            - description: Use this endpoint to record custom events, purchases, and update user profile attributes.
            - url: https://www.braze.com/docs/api/endpoints/user_data/post_user_track/

        - User data/Delete user:
            - description: Use this endpoint to delete any user profile by specifying a known user identifier.
            - url: https://www.braze.com/docs/api/endpoints/user_data/post_user_delete/

        - User data/Merge user:
            - Use this endpoint to merge one user into another user.
            - url: https://www.braze.com/docs/api/endpoints/user_data/post_users_merge/

        - User data/Track email alias user:
            - Use the `/users/track` endpoint to create a new alias-only user 
            by setting the _update_existing_only key with a value of false in the body of the request. 
            - url: https://www.braze.com/docs/api/endpoints/user_data/post_user_track/#creating-an-alias-only-user-profile
        
        ----------------------------------------------------------------------------------------------------
        '''

        return print(docs)
