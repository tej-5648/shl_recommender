import os
import re
import requests
import json
import glob

# Set to your deployed URL if you want to test production
API_URL = os.getenv("API_URL", "https://shl-recommender-2aqh.onrender.com/chat")

def parse_conversation(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split by Turn
    turns = re.split(r'### Turn \d+', content)[1:]
    
    messages = []
    expected_urls_per_turn = []
    
    for turn in turns:
        # Extract user message
        user_match = re.search(r'\*\*User\*\*\s*> (.*?)(?=\n\n\*\*Agent\*\*)', turn, re.DOTALL)
        if user_match:
            user_msg = user_match.group(1).strip().replace('\n> ', '\n')
            messages.append({"role": "user", "content": user_msg})
        
        # Extract expected urls (they are inside markdown links <https://...>)
        urls = re.findall(r'<(https://www\.shl\.com/products/product-catalog/view/[^>]+)>', turn)
        expected_urls_per_turn.append(urls)
        
        # Extract agent response for the context
        agent_match = re.search(r'\*\*Agent\*\*\s*(.*?)(?=\n\n_)', turn, re.DOTALL)
        if agent_match:
            agent_msg = agent_match.group(1).strip()
            messages.append({"role": "assistant", "content": agent_msg})
            
    return messages, expected_urls_per_turn

def evaluate():
    print(f"Testing against API: {API_URL}")
    traces = glob.glob("../sample_conversations/GenAI_SampleConversations/*.md")
    if not traces:
        print("No sample conversations found. Make sure they are extracted to ../sample_conversations/GenAI_SampleConversations/")
        return
        
    total_recall = 0
    total_queries = 0
    
    for trace in traces:
        print(f"\nEvaluating {os.path.basename(trace)}...")
        messages, expected_urls_per_turn = parse_conversation(trace)
        
        current_messages = []
        for i in range(0, len(messages), 2):
            if messages[i]["role"] != "user":
                continue
                
            current_messages.append(messages[i])
            expected_urls = expected_urls_per_turn[i//2]
            
            # Call API
            try:
                res = requests.post(API_URL, json={"messages": current_messages}, timeout=30)
                data = res.json()
            except Exception as e:
                print(f"  Turn {(i//2)+1}: Error calling API - {e}")
                if i+1 < len(messages):
                    current_messages.append(messages[i+1])
                continue
                
            retrieved_urls = [rec["url"] for rec in data.get("recommendations", [])]
            
            # If there are expected recommendations, this is a query we should score
            if expected_urls:
                total_queries += 1
                hits = sum(1 for url in expected_urls if url in retrieved_urls)
                recall = hits / len(expected_urls) if expected_urls else 1.0
                total_recall += recall
                print(f"  Turn {(i//2)+1}: Expected {len(expected_urls)}, Found {hits} -> Recall@10 = {recall:.2f}")
            else:
                # If no recommendations expected, verify our API returned empty
                if not retrieved_urls:
                    print(f"  Turn {(i//2)+1}: Correctly returned empty recommendations.")
                else:
                    print(f"  Turn {(i//2)+1}: WARNING - API returned {len(retrieved_urls)} recommendations but none were expected.")
            
            # Append agent response for next turn context
            if i+1 < len(messages):
                current_messages.append(messages[i+1])

    mean_recall = total_recall / total_queries if total_queries else 0
    print(f"\n=================================")
    print(f"Final Mean Recall@10: {mean_recall:.2f}")
    print(f"=================================")

if __name__ == '__main__':
    evaluate()
