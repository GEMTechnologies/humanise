import os
import pandas as pd
from transformers import (
    T5ForConditionalGeneration, 
    T5Tokenizer,
    Trainer,
    TrainingArguments,
    DataCollatorForSeq2Seq
)
from datasets import Dataset
import torch

def prepare_training_data():
    """Load and prepare the humanization dataset."""
    print("📂 Loading humanization dataset...")
    
    # Load our CSV
    df = pd.read_csv("training/humanization_dataset.csv")
    
    # Create training format: AI text → Human text
    train_data = []
    for _, row in df.iterrows():
        train_data.append({
            'input_text': f"humanize: {row['ai_text'][:512]}",  # Limit length
            'target_text': row['human_text'][:512]
        })
    
    print(f"✅ Prepared {len(train_data)} training examples")
    return Dataset.from_list(train_data)

def tokenize_function(examples, tokenizer):
    """Tokenize inputs and targets."""
    model_inputs = tokenizer(
        examples['input_text'],
        max_length=512,
        truncation=True,
        padding='max_length'
    )
    
    labels = tokenizer(
        examples['target_text'],
        max_length=512,
        truncation=True,
        padding='max_length'
    )
    
    model_inputs['labels'] = labels['input_ids']
    return model_inputs

def train_humanizer_model():
    """Main training function."""
    print("\n" + "="*60)
    print("🚀 TRAINING AI HUMANIZER MODEL")
    print("="*60)
    
    # 1. Load Model & Tokenizer
    model_name = "t5-small"  # 60M params - fast training
    print(f"\n1️⃣ Loading base model: {model_name}")
    tokenizer = T5Tokenizer.from_pretrained(model_name)
    model = T5ForConditionalGeneration.from_pretrained(model_name)
    
    # 2. Prepare Dataset
    print("\n2️⃣ Preparing training data...")
    dataset = prepare_training_data()
    
    # Tokenize
    print("   Tokenizing...")
    tokenized_dataset = dataset.map(
        lambda x: tokenize_function(x, tokenizer),
        batched=True,
        remove_columns=['input_text', 'target_text']
    )
    
    # 3. Training Configuration
    print("\n3️⃣ Configuring training...")
    output_dir = "./backend/models/humanizer_t5"
    os.makedirs(output_dir, exist_ok=True)
    
    training_args = TrainingArguments(
        output_dir=output_dir,
        num_train_epochs=3,
        per_device_train_batch_size=4,
        learning_rate=3e-4,
        save_steps=50,
        save_total_limit=2,
        logging_steps=10,
        evaluation_strategy="no",  # No validation set for now
        fp16=False,  # Set to True if you have GPU
        report_to="none"
    )
    
    # 4. Initialize Trainer
    data_collator = DataCollatorForSeq2Seq(
        tokenizer=tokenizer,
        model=model
    )
    
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset,
        data_collator=data_collator,
    )
    
    # 5. Train!
    print("\n4️⃣ Starting training...")
    print("   This will take 10-30 minutes on CPU...")
    print("   Watch for loss decreasing (good sign!)")
    print("   " + "-"*50)
    
    trainer.train()
    
    # 6. Save Model
    print("\n5️⃣ Saving trained model...")
    final_dir = "./backend/models/humanizer_final"
    model.save_pretrained(final_dir)
    tokenizer.save_pretrained(final_dir)
    
    print(f"\n✅ Training complete!")
    print(f"📁 Model saved to: {final_dir}")
    print("\n" + "="*60)
    print("🎯 NEXT STEPS:")
    print("="*60)
    print("1. Test the model: python training/test_model.py")
    print("2. Update backend to use local model (I'll help with this)")
    print("3. Compare: API vs Your Custom Model")
    
    return final_dir

if __name__ == "__main__":
    # Check if dataset exists
    if not os.path.exists("training/humanization_dataset.csv"):
        print("❌ Dataset not found!")
        print("Run: python training/data_loader.py first")
        exit(1)
    
    # Check for GPU
    if torch.cuda.is_available():
        print(f"✅ GPU detected: {torch.cuda.get_device_name(0)}")
        print("   Training will be MUCH faster!")
    else:
        print("⚠️  No GPU detected. Training on CPU (slow but works).")
    
    # Train
    train_humanizer_model()
