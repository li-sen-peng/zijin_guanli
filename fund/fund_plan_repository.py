from utils.db import fetch_one, execute_query
import json

class FundPlanRepository:
    @staticmethod
    def save_plan(user_id, plan_data):
        sql = '''
            INSERT OR REPLACE INTO fund_plan (
                user_id, initial_fund, year, yearly_max_loss,
                halfyear_first, halfyear_second,
                quarter_q1, quarter_q2, quarter_q3, quarter_q4,
                month_1, month_2, month_3, month_4, month_5, month_6,
                month_7, month_8, month_9, month_10, month_11, month_12,
                day_settings, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        '''
        
        day_settings = json.dumps(plan_data.get('day', {}))
        
        def get_float_value(data, key, default=0):
            val = data.get(key, default)
            try:
                return float(val)
            except:
                return float(default)
        
        def get_month_value(month_data, month_num, default=0):
            val = month_data.get(str(month_num), month_data.get(month_num, default))
            try:
                return float(val)
            except:
                return float(default)
        
        month_data = plan_data.get('month', {})
        
        params = (
            user_id,
            get_float_value(plan_data, 'initial_fund', 100000),
            int(plan_data.get('year', 0)),
            get_float_value(plan_data, 'yearly_max_loss', 20),
            get_float_value(plan_data.get('halfyear', {}), 'first', 12),
            get_float_value(plan_data.get('halfyear', {}), 'second', 8),
            get_float_value(plan_data.get('quarter', {}), 'q1', 7),
            get_float_value(plan_data.get('quarter', {}), 'q2', 5),
            get_float_value(plan_data.get('quarter', {}), 'q3', 5),
            get_float_value(plan_data.get('quarter', {}), 'q4', 3),
            get_month_value(month_data, 1, 0),
            get_month_value(month_data, 2, 0),
            get_month_value(month_data, 3, 0),
            get_month_value(month_data, 4, 0),
            get_month_value(month_data, 5, 0),
            get_month_value(month_data, 6, 0),
            get_month_value(month_data, 7, 0),
            get_month_value(month_data, 8, 0),
            get_month_value(month_data, 9, 0),
            get_month_value(month_data, 10, 0),
            get_month_value(month_data, 11, 0),
            get_month_value(month_data, 12, 0),
            day_settings
        )
        
        execute_query(sql, params)

    @staticmethod
    def load_plan(user_id):
        sql = '''
            SELECT * FROM fund_plan WHERE user_id = ?
        '''
        
        row = fetch_one(sql, (user_id,))
        
        if row:
            return {
                'user_id': row[0],
                'initial_fund': row[1],
                'year': row[2],
                'yearly_max_loss': row[3],
                'halfyear': {
                    'first': row[4],
                    'second': row[5]
                },
                'quarter': {
                    'q1': row[6],
                    'q2': row[7],
                    'q3': row[8],
                    'q4': row[9]
                },
                'month': {
                    '1': row[10],
                    '2': row[11],
                    '3': row[12],
                    '4': row[13],
                    '5': row[14],
                    '6': row[15],
                    '7': row[16],
                    '8': row[17],
                    '9': row[18],
                    '10': row[19],
                    '11': row[20],
                    '12': row[21]
                },
                'day': json.loads(row[22] or '{}')
            }
        return None

    @staticmethod
    def plan_exists(user_id):
        sql = 'SELECT COUNT(*) FROM fund_plan WHERE user_id = ?'
        row = fetch_one(sql, (user_id,))
        return row[0] > 0