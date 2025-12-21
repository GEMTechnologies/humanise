from datasets import load_dataset
import pandas as pd
import os

def load_humanization_data(num_examples=100, save_csv=True):
    """
    Loads AI vs Human text pairs for humanizer training/analysis.
    Uses argilla/distilabel-intel-orca-dpo-pairs (modern Parquet format).
    
    Returns:
        dataset: HuggingFace Dataset object
        pairs: List of (ai_text, human_text) tuples
    """
    print("📥 Downloading AI vs Human preference dataset...")
    print("   Source: argilla/distilabel-intel-orca-dpo-pairs")
    
    # Load a subset (chosen vs rejected responses)
    dataset = load_dataset(
        "argilla/distilabel-intel-orca-dpo-pairs", 
        split=f"train[:{num_examples}]"
    )
    
    print(f"✅ Loaded {len(dataset)} examples.")
    
    # Extract pairs: "chosen" (human-preferred) vs "rejected" (AI-typical)
    pairs = []
    for item in dataset:
        # These datasets have "chosen" and "rejected" responses
        if 'chosen' in item and 'rejected' in item:
            ai_text = item['rejected']
            human_text = item['chosen']
            pairs.append({
                'ai_text': ai_text,
                'human_text': human_text,
                'prompt': item.get('prompt', '')
            })
    
    print(f"📊 Extracted {len(pairs)} training pairs.")
    
    # Save to CSV for inspection
    if save_csv:
        df = pd.DataFrame(pairs)
        csv_path = "training/humanization_dataset.csv"
        df.to_csv(csv_path, index=False)
        print(f"💾 Saved to: {csv_path}")
        print(f"\n🔍 Preview:")
        print(df.head(2))
    
    return dataset, pairs

if __name__ == "__main__":
    dataset, pairs = load_humanization_data(num_examples=100)
    
    print("\n" + "="*60)
    print("✨ Dataset ready for training/analysis!")
    print("="*60)
    print(f"📁 File: training/humanization_dataset.csv")
    print(f"📈 Pairs: {len(pairs)}")
    print("\nNext steps:")
    print("1. Open the CSV to see AI vs Human differences")
    print("2. Run training/train.py to fine-tune a model")
    print("3. Or just use these insights to improve prompts")
