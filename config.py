# ============================================================
#  MedXMiner — Configuration & Constants
# ============================================================

CSS = """<style>
.main-header{font-size:2.3rem;font-weight:700;background:linear-gradient(90deg,#1a5276,#2e86c1);-webkit-background-clip:text;-webkit-text-fill-color:transparent;text-align:center;padding:.8rem 0}
.sub-header{font-size:1.05rem;color:#5d6d7e;text-align:center;margin-bottom:1.8rem}
.insight-box{background:linear-gradient(135deg,#e8f8f5,#d5f5e3);border-radius:10px;padding:1.5rem;margin:1rem 0;border-left:5px solid #27ae60}
</style>"""

STOP_WORDS = {
    "the","a","an","is","it","to","of","and","in","for","on","with","was","are",
    "were","been","be","have","has","had","do","does","did","but","at","by",
    "from","or","as","if","not","no","so","that","this","my","me","i","we",
    "they","he","she","you","your","his","her","its","our","their","what",
    "which","who","whom","how","when","where","why","can","will","would",
    "could","should","may","might","shall","must","am","than","very","just",
    "about","also","after","before","more","most","some","any","all","each",
    "every","both","few","other","into","through","during","out","up","down",
    "then","once","here","there","only","own","same","too","over","such",
    "get","got","take","taking","took","taken","one","two","first","even",
    "new","now","way","well","like","back","still","since","long","much",
    "make","made","many","don","ve","ll","re","didn","doesn","hasn","haven",
    "isn","wasn","weren","won","wouldn","couldn","shouldn","really","thing",
    "things","going","being","went","come","came","day","days","time","times",
    "use","used","using","started","start","feel","feeling","felt","week",
    "weeks","month","months","year","years","mg","dr","doctor","drug",
    "medication","medicine","pill","pills","tablet","dose","say","said",
    "know","think","see","go","give","given","try","tried","put","want",
    "need","told","tell","found","ask","asked","seem","seemed","lot","bit",
    "without","however","though","although","another","around","away","us",
    "something","nothing","everything","anything","someone","anyone","cant",
    "dont","wont","didnt","doesnt","im","ive","id","thats","hes","shes",
    "theyre","youre","youve","weve","theyd","youd","wed","able","per"
}

SIDE_EFFECT_COLORS = {
    "No Side Effects": "#27ae60",
    "Mild Side Effects": "#f1c40f",
    "Moderate Side Effects": "#e67e22",
    "Severe Side Effects": "#e74c3c",
    "Extremely Severe Side Effects": "#8e44ad"
}

SIDE_EFFECT_ORDER = [
    "No Side Effects",
    "Mild Side Effects",
    "Moderate Side Effects",
    "Severe Side Effects",
    "Extremely Severe Side Effects"
]

EFFECTIVENESS_OPTIONS = [
    "Highly Effective",
    "Considerably Effective",
    "Moderately Effective",
    "Marginally Effective",
    "Ineffective"
]