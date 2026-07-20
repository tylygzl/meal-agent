"""
餐盘日记 — 食材库 + 食谱库
从小程序 recipe-data.js 迁移
"""

# 29 种食材
FOODS = [
    {"id":"chicken_breast","name":"鸡胸肉","category":"肉类","calories_per_100g":133},
    {"id":"beef","name":"牛肉","category":"肉类","calories_per_100g":125},
    {"id":"chicken_leg","name":"鸡腿","category":"肉类","calories_per_100g":181},
    {"id":"shrimp","name":"虾仁","category":"肉类","calories_per_100g":99},
    {"id":"lean_pork","name":"瘦猪肉","category":"肉类","calories_per_100g":143},
    {"id":"duck_breast","name":"鸭胸肉","category":"肉类","calories_per_100g":140},
    {"id":"egg","name":"鸡蛋","category":"蛋类","calories_per_100g":144},
    {"id":"salmon","name":"三文鱼","category":"水产","calories_per_100g":208},
    {"id":"white_fish","name":"鲈鱼","category":"水产","calories_per_100g":105},
    {"id":"broccoli","name":"西兰花","category":"蔬菜","calories_per_100g":34},
    {"id":"tomato","name":"番茄","category":"蔬菜","calories_per_100g":18},
    {"id":"lettuce","name":"生菜","category":"蔬菜","calories_per_100g":15},
    {"id":"cucumber","name":"黄瓜","category":"蔬菜","calories_per_100g":16},
    {"id":"onion","name":"洋葱","category":"蔬菜","calories_per_100g":40},
    {"id":"carrot","name":"胡萝卜","category":"蔬菜","calories_per_100g":37},
    {"id":"mushroom","name":"蘑菇","category":"蔬菜","calories_per_100g":22},
    {"id":"green_pepper","name":"青椒","category":"蔬菜","calories_per_100g":20},
    {"id":"cabbage","name":"白菜","category":"蔬菜","calories_per_100g":13},
    {"id":"celery","name":"芹菜","category":"蔬菜","calories_per_100g":14},
    {"id":"spinach","name":"菠菜","category":"蔬菜","calories_per_100g":23},
    {"id":"bean_sprouts","name":"豆芽","category":"蔬菜","calories_per_100g":18},
    {"id":"winter_melon","name":"冬瓜","category":"蔬菜","calories_per_100g":12},
    {"id":"eggplant","name":"茄子","category":"蔬菜","calories_per_100g":21},
    {"id":"tofu","name":"豆腐","category":"豆制品","calories_per_100g":76},
    {"id":"tofu_skin","name":"豆腐皮","category":"豆制品","calories_per_100g":150},
    {"id":"oats","name":"燕麦","category":"主食","calories_per_100g":377},
    {"id":"sweet_potato","name":"红薯","category":"主食","calories_per_100g":86},
    {"id":"corn","name":"玉米","category":"主食","calories_per_100g":112},
    {"id":"milk","name":"牛奶","category":"乳制品","calories_per_100g":66},
    {"id":"yogurt","name":"酸奶","category":"乳制品","calories_per_100g":72},
    {"id":"wood_ear","name":"木耳","category":"菌菇","calories_per_100g":21},
]

# 55 道食谱
RECIPES = [
  {"id":"recipe_001","name":"燕麦牛奶粥","calories":250,"duration":10,"difficulty":"简单","meal_type":"breakfast","ingredients":[{"food_id":"oats","name":"燕麦","amount":"40g"},{"food_id":"milk","name":"牛奶","amount":"250ml"}],"steps":["燕麦片放入碗中","牛奶加热至微沸，倒入燕麦中","搅拌均匀，静置 3 分钟至燕麦软糯即可"],"tags":["早餐","快手","高纤维"]},
  {"id":"recipe_002","name":"水煮蛋 + 蒸红薯","calories":280,"duration":25,"difficulty":"简单","meal_type":"breakfast","ingredients":[{"food_id":"egg","name":"鸡蛋","amount":"2个"},{"food_id":"sweet_potato","name":"红薯","amount":"200g"}],"steps":["红薯洗净，放入蒸锅，大火蒸 20 分钟","鸡蛋冷水下锅，水沸后煮 7 分钟捞出","鸡蛋过冷水剥壳，与红薯一起装盘即可"],"tags":["早餐","高蛋白","饱腹"]},
  {"id":"recipe_003","name":"番茄鸡蛋三明治","calories":220,"duration":10,"difficulty":"简单","meal_type":"breakfast","ingredients":[{"food_id":"egg","name":"鸡蛋","amount":"2个"},{"food_id":"tomato","name":"番茄","amount":"1个"}],"steps":["鸡蛋打散加少许盐，番茄切片","平底锅少油，倒入蛋液摊成蛋饼","蛋饼对折，夹入番茄片，小火烘 1 分钟即可"],"tags":["早餐","快手","低碳"]},
  {"id":"recipe_004","name":"玉米牛奶套餐","calories":210,"duration":15,"difficulty":"简单","meal_type":"breakfast","ingredients":[{"food_id":"corn","name":"玉米","amount":"1根"},{"food_id":"milk","name":"牛奶","amount":"250ml"}],"steps":["玉米剥去外皮和须，放入锅中加水煮熟","牛奶加热至温热"],"tags":["早餐","快手","高纤维"]},
  {"id":"recipe_005","name":"西兰花炒鸡胸","calories":320,"duration":20,"difficulty":"简单","meal_type":"lunch","ingredients":[{"food_id":"chicken_breast","name":"鸡胸肉","amount":"150g"},{"food_id":"broccoli","name":"西兰花","amount":"200g"},{"food_id":"onion","name":"洋葱","amount":"半个"}],"steps":["鸡胸肉切片，加盐和料酒腌制 5 分钟","西兰花掰小朵，焯水 1 分钟","洋葱切丝爆香，鸡胸肉翻炒至变色","加入西兰花翻炒，加盐和黑胡椒调味"],"tags":["午餐","高蛋白","快手","减脂"]},
  {"id":"recipe_006","name":"番茄牛肉","calories":380,"duration":30,"difficulty":"中等","meal_type":"lunch","ingredients":[{"food_id":"beef","name":"牛肉","amount":"150g"},{"food_id":"tomato","name":"番茄","amount":"2个"},{"food_id":"onion","name":"洋葱","amount":"半个"}],"steps":["牛肉切薄片腌制 10 分钟","番茄切块，洋葱切丝","热锅少油，牛肉滑炒盛出","炒洋葱番茄出汁，倒回牛肉小火焖 3 分钟"],"tags":["午餐","高蛋白","下饭"]},
  {"id":"recipe_007","name":"虾仁豆腐","calories":280,"duration":15,"difficulty":"简单","meal_type":"lunch","ingredients":[{"food_id":"shrimp","name":"虾仁","amount":"150g"},{"food_id":"tofu","name":"豆腐","amount":"200g"},{"food_id":"carrot","name":"胡萝卜","amount":"半根"}],"steps":["虾仁去虾线腌制","豆腐切块，胡萝卜切片","先炒胡萝卜，再放虾仁翻炒变色","加入豆腐轻轻翻炒，加盐和生抽调味"],"tags":["午餐","高蛋白","低脂","快手"]},
  {"id":"recipe_008","name":"青椒炒鸡腿肉","calories":350,"duration":25,"difficulty":"中等","meal_type":"lunch","ingredients":[{"food_id":"chicken_leg","name":"鸡腿","amount":"2个"},{"food_id":"green_pepper","name":"青椒","amount":"2个"},{"food_id":"onion","name":"洋葱","amount":"半个"}],"steps":["鸡腿去骨切丁腌制 10 分钟","青椒切块，洋葱切丝","鸡腿肉煸炒至表面金黄","加入洋葱青椒翻炒 2 分钟，加蚝油调味"],"tags":["午餐","高蛋白","下饭"]},
  {"id":"recipe_009","name":"洋葱炒蛋","calories":230,"duration":10,"difficulty":"简单","meal_type":"lunch","ingredients":[{"food_id":"egg","name":"鸡蛋","amount":"3个"},{"food_id":"onion","name":"洋葱","amount":"1个"}],"steps":["鸡蛋打散加盐，洋葱切丝","先炒洋葱至透明","倒入蛋液，凝固后翻炒加黑胡椒"],"tags":["午餐","快手","家常"]},
  {"id":"recipe_010","name":"三文鱼蔬菜沙拉","calories":360,"duration":15,"difficulty":"简单","meal_type":"lunch","ingredients":[{"food_id":"salmon","name":"三文鱼","amount":"120g"},{"food_id":"lettuce","name":"生菜","amount":"100g"},{"food_id":"cucumber","name":"黄瓜","amount":"半根"},{"food_id":"tomato","name":"番茄","amount":"半个"}],"steps":["三文鱼加盐黑胡椒腌制 5 分钟","两面各煎 2 分钟至金黄","生菜撕碎、黄瓜切片、番茄切块铺底","三文鱼放上，淋柠檬汁"],"tags":["午餐","高蛋白","低碳","轻食"]},
  {"id":"recipe_011","name":"白菜豆腐汤","calories":150,"duration":20,"difficulty":"简单","meal_type":"dinner","ingredients":[{"food_id":"cabbage","name":"白菜","amount":"200g"},{"food_id":"tofu","name":"豆腐","amount":"200g"},{"food_id":"shrimp","name":"虾仁","amount":"50g"}],"steps":["白菜洗净切段，豆腐切块","锅中加水烧开，放入白菜煮 3 分钟","加入豆腐和虾仁煮 5 分钟","加盐和白胡椒粉调味，撒葱花出锅"],"tags":["晚餐","低脂","暖胃","轻食"]},
  {"id":"recipe_012","name":"黄瓜木耳炒鸡蛋","calories":210,"duration":10,"difficulty":"简单","meal_type":"dinner","ingredients":[{"food_id":"egg","name":"鸡蛋","amount":"2个"},{"food_id":"cucumber","name":"黄瓜","amount":"1根"},{"food_id":"mushroom","name":"蘑菇","amount":"50g"}],"steps":["鸡蛋打散炒熟盛出","黄瓜切片和蘑菇翻炒 2 分钟","倒回鸡蛋翻炒均匀，加盐调味"],"tags":["晚餐","快手","低脂","家常"]},
  {"id":"recipe_013","name":"蘑菇炒鸡胸","calories":280,"duration":20,"difficulty":"简单","meal_type":"dinner","ingredients":[{"food_id":"chicken_breast","name":"鸡胸肉","amount":"150g"},{"food_id":"mushroom","name":"蘑菇","amount":"150g"},{"food_id":"carrot","name":"胡萝卜","amount":"半根"}],"steps":["鸡胸肉切片腌制 5 分钟","蘑菇撕小朵，胡萝卜切片","鸡胸肉滑炒盛出","炒蘑菇和胡萝卜，倒回鸡胸肉调味"],"tags":["晚餐","高蛋白","低脂"]},
  {"id":"recipe_014","name":"胡萝卜炒牛肉","calories":310,"duration":25,"difficulty":"中等","meal_type":"dinner","ingredients":[{"food_id":"beef","name":"牛肉","amount":"120g"},{"food_id":"carrot","name":"胡萝卜","amount":"1根"},{"food_id":"green_pepper","name":"青椒","amount":"1个"}],"steps":["牛肉切丝腌制 10 分钟","胡萝卜切丝，青椒切丝","牛肉丝滑炒盛出","炒胡萝卜丝 2 分钟变软，加青椒丝和牛肉调味"],"tags":["晚餐","高蛋白","营养均衡"]},
  {"id":"recipe_015","name":"凉拌生菜黄瓜","calories":120,"duration":10,"difficulty":"简单","meal_type":"dinner","ingredients":[{"food_id":"lettuce","name":"生菜","amount":"150g"},{"food_id":"cucumber","name":"黄瓜","amount":"1根"},{"food_id":"tomato","name":"番茄","amount":"1个"},{"food_id":"onion","name":"洋葱","amount":"1/4个"}],"steps":["生菜撕碎，黄瓜拍碎切段，番茄切块，洋葱切细丝","调汁：醋+生抽+盐+香油","淋入料汁拌匀"],"tags":["晚餐","凉拌","低脂","快手","素食"]},
  {"id":"recipe_016","name":"菠菜豆腐汤","calories":130,"duration":15,"difficulty":"简单","meal_type":"dinner","ingredients":[{"food_id":"spinach","name":"菠菜","amount":"150g"},{"food_id":"tofu","name":"豆腐","amount":"200g"},{"food_id":"egg","name":"鸡蛋","amount":"1个"}],"steps":["菠菜焯水去草酸","豆腐切块入锅加水烧开煮 3 分钟","放入菠菜，淋入蛋液","加盐和香油调味"],"tags":["晚餐","汤类","快手","低脂","暖胃"]},
  {"id":"recipe_017","name":"冬瓜瘦肉汤","calories":160,"duration":25,"difficulty":"简单","meal_type":"dinner","ingredients":[{"food_id":"winter_melon","name":"冬瓜","amount":"300g"},{"food_id":"lean_pork","name":"瘦猪肉","amount":"100g"},{"food_id":"mushroom","name":"蘑菇","amount":"50g"}],"steps":["冬瓜去皮切薄片，猪肉切片腌制","蘑菇撕小朵","冬瓜煮 5 分钟至半透明","加入肉片蘑菇煮 3 分钟，加盐白胡椒调味"],"tags":["晚餐","汤类","低脂","清淡","暖胃"]},
  {"id":"recipe_018","name":"番茄鱼片汤","calories":180,"duration":25,"difficulty":"中等","meal_type":"dinner","ingredients":[{"food_id":"white_fish","name":"鲈鱼","amount":"200g"},{"food_id":"tomato","name":"番茄","amount":"2个"},{"food_id":"tofu","name":"豆腐","amount":"100g"},{"food_id":"onion","name":"洋葱","amount":"1/4个"}],"steps":["鲈鱼取肉切片腌制 10 分钟","番茄炒出汁加水烧开","放入豆腐煮 3 分钟","转小火滑入鱼片煮 2 分钟至变白调味"],"tags":["晚餐","汤类","高蛋白","低脂","暖胃"]},
]
