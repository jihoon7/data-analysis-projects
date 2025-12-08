#!/usr/bin/env python
# coding: utf-8

# In[5]:


import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from gensim.models import Word2Vec
from nltk.tokenize import word_tokenize


# In[6]:


# ✅ 결과 저장 폴더 생성 (자동 분석 → `results/results_auto/`)
results_path = "C:/Users/user/Desktop/data-analysis-projects/natural language processing/results/results_auto/"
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
documents = [electronics_text, business_text]

# ✅ Step 1: TF-IDF 벡터화 (상위 15개 키워드 자동 추출)
vectorizer = TfidfVectorizer(max_features=15)
tfidf_matrix = vectorizer.fit_transform(documents)
keywords = vectorizer.get_feature_names_out()
print("자동 추출된 주요 키워드:", keywords)

# ✅ Step 2: 코사인 유사도 계산 및 히트맵 저장
cosine_sim = cosine_similarity(tfidf_matrix)
df_sim = pd.DataFrame(cosine_sim, index=['전자기기', '사업관리'], columns=['전자기기', '사업관리'])

print("\n📊 코사인 유사도 수치:")
print(df_sim)

plt.figure(figsize=(6, 4))
sns.heatmap(df_sim, annot=True, cmap="coolwarm", linewidths=0.5)
plt.title("직무 키워드 관계 히트맵 (Auto)")
plt.savefig(f"{results_path}heatmap_auto.png", dpi=300)
plt.show()

# ✅ Step 3: Word2Vec을 활용한 키워드 확장
tokenized_docs = [word_tokenize(electronics_text), word_tokenize(business_text)]
model = Word2Vec(sentences=tokenized_docs, vector_size=100, window=5, min_count=1, workers=4)

def get_similar_words(word, topn=2):
    try:
        return model.wv.most_similar(word, topn=topn)
    except KeyError:
        return []

for word in keywords[:5]:
    print(f"'{word}'과(와) 연관된 키워드:", get_similar_words(word))

# ✅ Step 4: 직무 간 연관성 분석
electronics_keywords_set = set(word_tokenize(electronics_text)) & set(keywords)
business_keywords_set = set(word_tokenize(business_text)) & set(keywords)

common_keywords = electronics_keywords_set.intersection(business_keywords_set)
electronics_unique = electronics_keywords_set - business_keywords_set
business_unique = business_keywords_set - electronics_keywords_set

print("\n🔗 공통 키워드:", common_keywords)
print("📘 전자기기 직무 독립 키워드:", electronics_unique)
print("📗 사업관리 직무 독립 키워드:", business_unique)

# ✅ Step 5: 네트워크 그래프 시각화 및 저장
G = nx.Graph()
color_map = {"공통": "yellow", "전자기기": "blue", "사업관리": "green"}
node_colors = []
labels = {}
node_sizes = []

for word in common_keywords:
    G.add_node(word)
    labels[word] = word
    node_colors.append(color_map["공통"])
    node_sizes.append(800)

for word in electronics_unique:
    G.add_node(word)
    labels[word] = word
    node_colors.append(color_map["전자기기"])
    node_sizes.append(500)

for word in business_unique:
    G.add_node(word)
    labels[word] = word
    node_colors.append(color_map["사업관리"])
    node_sizes.append(500)

if len(G.nodes) != len(node_sizes):
    print(f"⚠️ 노드 개수({len(G.nodes)})와 node_sizes 길이({len(node_sizes)})가 다릅니다. 자동 조정합니다.")
    node_sizes = [500] * len(G.nodes)

edges = []
for word in keywords:
    similar_words = get_similar_words(word, topn=1)
    if similar_words:
        if similar_words[0][0] in G.nodes:
            edges.append((word, similar_words[0][0]))
G.add_edges_from(edges)

plt.figure(figsize=(12, 8))
pos = nx.spring_layout(G, k=1.2)
nx.draw(G, pos, with_labels=False, node_color=node_colors, edge_color="gray",
        node_size=node_sizes, font_size=12, font_family='Malgun Gothic')

for node, (x, y) in pos.items():
    plt.text(x, y, node, fontsize=10, ha='center', va='center', color='black',
             bbox=dict(facecolor='white', edgecolor='none', boxstyle='round,pad=0.3'))

plt.title("최적화된 직무 키워드 네트워크 (Auto)", fontsize=16)
plt.savefig(f"{results_path}network_graph_auto.png", dpi=300)
plt.show()

# ✅ Step 6: 직무 간 유사도 결과 저장
with open(f"{results_path}cosine_similarity_auto.txt", "w", encoding="utf-8") as f:
    f.write(f"직무 간 유사도: {cosine_sim[0, 1]:.3f}")


# In[ ]:




