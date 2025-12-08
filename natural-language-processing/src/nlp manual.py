#!/usr/bin/env python
# coding: utf-8

# In[20]:


import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
import numpy as np
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from konlpy.tag import Okt


# In[21]:


# ✅ 결과 저장 폴더 생성 (사람 기준 분석 → `results/results_manual/`)
results_path = "C:/Users/user/Desktop/data-analysis-projects/natural language processing/results/results_manual/"
os.makedirs(results_path, exist_ok=True)

# ✅ 한글 폰트 설정
plt.rc('font', family='Malgun Gothic')
plt.rc('axes', unicode_minus=False)

# ✅ 데이터 불러오기
file_path_1 = "C:/Users/user/Desktop/data-analysis-projects/natural language processing/data/직무기술서_전자기기.csv"
file_path_2 = "C:/Users/user/Desktop/data-analysis-projects/natural language processing/data/직무기술서_사업관리.csv"

df_electronics = pd.read_csv(file_path_1)
df_business = pd.read_csv(file_path_2)

# ✅ 데이터 전처리
def clean_text(df):
    df_cleaned = df.iloc[3:, :2].reset_index(drop=True)
    df_cleaned.columns = ['항목', '내용']
    df_cleaned = df_cleaned.dropna()
    return " ".join(df_cleaned['내용'].astype(str))

electronics_text = clean_text(df_electronics)
business_text = clean_text(df_business)

# ✅ 자연어처리(NLP) 활용한 키워드 추출
okt = Okt()
stopwords = set(["이란", "위함", "등", "및", "을", "를", "이", "가", "은", "는", "하", "고", "에", "의", "와", "과", "로", "하여", "하는", "한다", "하였다", "적용", "사용", "수행", "관련", "관리", "기능"])

def extract_keywords(text):
    words = okt.nouns(text)
    words = [word for word in words if word not in stopwords and len(word) > 1]
    return Counter(words).most_common(50)

electronics_keywords = extract_keywords(electronics_text)
business_keywords = extract_keywords(business_text)

# ✅ 키워드 카테고리 분류 (지식, 기술, 태도)
categorized_keywords = {"지식": [], "기술": [], "태도": []}

knowledge_terms = ["기술", "이론", "원리", "분석", "설계", "데이터"]
skill_terms = ["운영", "제작", "구현", "평가", "개발", "테스트"]
attitude_terms = ["책임", "협력", "소통", "윤리", "자세", "태도"]

for keyword, freq in electronics_keywords + business_keywords:
    if keyword in knowledge_terms:
        categorized_keywords["지식"].append(keyword)
    elif keyword in skill_terms:
        categorized_keywords["기술"].append(keyword)
    elif keyword in attitude_terms:
        categorized_keywords["태도"].append(keyword)

# ✅ 히트맵 시각화 + 저장
def draw_heatmap(categorized_keywords, title, filename):
    keyword_list = sum(categorized_keywords.values(), [])
    co_occurrence_matrix = pd.DataFrame(0, index=keyword_list, columns=keyword_list)
    for category, keywords in categorized_keywords.items():
        for i in range(len(keywords)):
            for j in range(i + 1, len(keywords)):
                co_occurrence_matrix.loc[keywords[i], keywords[j]] += 1
                co_occurrence_matrix.loc[keywords[j], keywords[i]] += 1
    
    np.fill_diagonal(co_occurrence_matrix.values, 0)
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(co_occurrence_matrix, cmap="coolwarm", annot=False, linewidths=0.5, square=False)
    plt.xticks(rotation=45, fontsize=12)
    plt.yticks(fontsize=12)
    plt.title(title, fontsize=16)
    
    plt.savefig(f"{results_path}{filename}.png", dpi=300)
    plt.show()

draw_heatmap(categorized_keywords, "직무 키워드 관계 히트맵", "heatmap_manual")

# ✅ 네트워크 그래프 시각화 + 저장
def draw_network_graph(categorized_keywords, filename):
    G = nx.Graph()
    color_map = {"지식": "yellow", "기술": "blue", "태도": "green"}
    node_colors = []
    labels = {}
    edges = []

    for category, keywords in categorized_keywords.items():
        for keyword in keywords:
            G.add_node(keyword)
            labels[keyword] = keyword
            node_colors.append(color_map[category])

    keywords_all = sum(categorized_keywords.values(), [])
    for i in range(len(keywords_all)):
        for j in range(i + 1, len(keywords_all)):
            edges.append((keywords_all[i], keywords_all[j]))
    G.add_edges_from(edges)
    
    pos = nx.spring_layout(G, k=0.6, seed=42)
    plt.figure(figsize=(12, 10))
    
    nx.draw(G, pos, with_labels=True, labels=labels, node_color=node_colors[:len(G.nodes)], edge_color="gray",
            font_family='Malgun Gothic', font_size=14, node_size=2000, edgecolors='black')
    
    plt.title("직무 키워드 네트워크 그래프", fontsize=16)
    plt.savefig(f"{results_path}{filename}.png", dpi=300)
    plt.show()

draw_network_graph(categorized_keywords, "network_graph_manual")

# ✅ 직무 간 거리 계산 및 비교 분석 + 저장
vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform([
    " ".join([kw[0] for kw in electronics_keywords]),
    " ".join([kw[0] for kw in business_keywords])
])

similarity_score = cosine_similarity(tfidf_matrix)[0, 1]
print(f"직무 간 유사도: {similarity_score:.3f}")

with open(f"{results_path}cosine_similarity_manual.txt", "w", encoding="utf-8") as f:
    f.write(f"직무 간 유사도: {similarity_score:.3f}")


# In[ ]:





# In[ ]:




