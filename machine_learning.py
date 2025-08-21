
import pandas as pd
import numpy as np
from sklearn.impute import SimpleImputer, KNNImputer
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer
import streamlit as st
from sklearn.linear_model import LinearRegression
import textwrap
import os
import google.generativeai as genai


def show_data_imputation_methods(uploaded_file):
    try:


        # 🔹 Helper function for highlighting changes
        def highlight_changes(original, new_df, changed_cols):
            def style_changes(val, orig_val):
                if pd.isna(orig_val) and not pd.isna(val):
                    return "background-color: yellow"
                elif val != orig_val:
                    return "background-color: lightgreen"
                return ""
            return new_df.style.apply(
                lambda col: [style_changes(v, o) if col.name in changed_cols else "" 
                             for v, o in zip(col, original[col.name])],
                axis=0
            )

        # 📂 If no file provided, show message
        if uploaded_file is None:
            st.info("⬆ Please upload a CSV file to continue.")
            return
        
        # 📄 Read CSV
        df = pd.read_csv(uploaded_file)
        st.subheader("📂 Original Dataset")
        st.dataframe(df)

        # 🔍 Column detection
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

        if not numeric_cols and not categorical_cols:
            st.error("⚠ No valid numeric or categorical columns found in the dataset.")
            return

        # 1️⃣ Drop Missing Values
        st.markdown("### 1️⃣ Drop Missing Values")
        st.dataframe(df.dropna())

        # 2️⃣ Mean Imputation
        if numeric_cols:
            mean_df = df.copy()
            mean_df[numeric_cols] = SimpleImputer(strategy="mean").fit_transform(mean_df[numeric_cols])
            st.markdown("### 2️⃣ Mean Imputation (Highlighted Changes)")
            st.dataframe(highlight_changes(df, mean_df, numeric_cols))

        # 3️⃣ Median Imputation
        if numeric_cols:
            median_df = df.copy()
            median_df[numeric_cols] = SimpleImputer(strategy="median").fit_transform(median_df[numeric_cols])
            st.markdown("### 3️⃣ Median Imputation (Highlighted Changes)")
            st.dataframe(highlight_changes(df, median_df, numeric_cols))

        # 4️⃣ Mode Imputation
        mode_df = pd.DataFrame(SimpleImputer(strategy="most_frequent").fit_transform(df), columns=df.columns)
        st.markdown("### 4️⃣ Mode (Most Frequent) Imputation (Highlighted Changes)")
        st.dataframe(highlight_changes(df, mode_df, df.columns.tolist()))

        # 5️⃣ Constant Value Imputation
        constant_df = pd.DataFrame(SimpleImputer(strategy="constant", fill_value="Missing").fit_transform(df), columns=df.columns)
        st.markdown("### 5️⃣ Constant Value Imputation (Highlighted Changes)")
        st.dataframe(highlight_changes(df, constant_df, df.columns.tolist()))

        # 6️⃣ KNN Imputation
        if numeric_cols:
            knn_df = df.copy()
            knn_df[numeric_cols] = KNNImputer(n_neighbors=3).fit_transform(knn_df[numeric_cols])
            st.markdown("### 6️⃣ KNN Imputation (Highlighted Changes)")
            st.dataframe(highlight_changes(df, knn_df, numeric_cols))

        # 7️⃣ Iterative Imputation
        if numeric_cols:
            iterative_df = df.copy()
            iterative_df[numeric_cols] = IterativeImputer(random_state=42).fit_transform(iterative_df[numeric_cols])
            st.markdown("### 7️⃣ Iterative Imputation (MICE) (Highlighted Changes)")
            st.dataframe(highlight_changes(df, iterative_df, numeric_cols))

    except Exception as e:
        st.error(f"❌ Error reading file or processing data: {e}")



import streamlit as st
import pandas as pd
from sklearn.linear_model import LinearRegression

def show_dropped_category_effect(df, categorical_col, target_col, numeric_cols):
    try:
        df_full = pd.get_dummies(df, drop_first=False)
        X_full = df_full.drop(columns=[target_col])
        y = df_full[target_col]

        model_full = LinearRegression()
        model_full.fit(X_full, y)

        st.markdown("### 🔹 Model WITHOUT Dropping Category")
        st.write("Intercept:", model_full.intercept_)
        st.write(pd.DataFrame({
            "Feature": X_full.columns,
            "Coefficient": model_full.coef_
        }))

        df_drop = pd.get_dummies(df, drop_first=True)
        X_drop = df_drop.drop(columns=[target_col])

        model_drop = LinearRegression()
        model_drop.fit(X_drop, y)

        st.markdown("### 🔹 Model WITH Dropping First Category")
        st.write("Intercept:", model_drop.intercept_)
        st.write(pd.DataFrame({
            "Feature": X_drop.columns,
            "Coefficient": model_drop.coef_
        }))

        st.markdown("### 📌 Interpretation")
        st.write(f"- '{categorical_col}' first category was dropped.")
        st.write(f"- The dropped category’s effect is absorbed into the intercept.")
        st.write("- The coefficients for the remaining categories represent the difference from the dropped category.")
    except Exception as e:
        st.error(f"❌ Error processing data: {e}")



def generate_initializer_blog():
    """
    Returns a formatted blog post string summarizing common weight initialization techniques
    and their recommended use cases in neural network training.
    """

    blog = []

    blog.append("# Understanding Weight Initialization Techniques\n")
    blog.append("Proper weight initialization is crucial in deep learning—it affects convergence speed, training stability, and generalization performance.\n")

    # Zero Initialization
    blog.append("## Zero Initialization\n"
                "- **Description**: All weights are initialized to zero.\n"
                "- **Drawbacks**: Causes symmetry—neurons learn the same features, preventing effective learning. :contentReference[oaicite:0]{index=0}\n")

    # Random Initialization
    blog.append("## Random Initialization (Uniform or Normal)\n"
                "- **Description**: Weights are assigned small random values to break symmetry.\n"
                "- **Drawbacks**: Poorly scaled ranges may lead to vanishing or exploding gradients. :contentReference[oaicite:1]{index=1}\n")

    # Glorot / Xavier Initialization
    blog.append("## Xavier (Glorot) Initialization\n"
                "- **Description**: Scales weights based on both fan-in and fan-out, typically drawn from a truncated normal (std = √(2/(fan-in + fan-out))) or uniform distribution :contentReference[oaicite:2]{index=2}.\n"
                "- **Use Cases**: Ideal for sigmoid or tanh activations—helps preserve variance across layers. :contentReference[oaicite:3]{index=3}\n")

    # He Initialization
    blog.append("## He (Kaiming) Initialization\n"
                "- **Description**: Draws weights based on fan-in only, from normal (std = √(2/fan-in)) or uniform distributions :contentReference[oaicite:4]{index=4}.\n"
                "- **Use Cases**: Designed for ReLU and its variants—maintains gradient flow in deep networks. :contentReference[oaicite:5]{index=5}\n")

    # LeCun Initialization
    blog.append("## LeCun Initialization\n"
                "- **Description**: Weights drawn with variance = 1/fan-in, from a normal or uniform distribution :contentReference[oaicite:6]{index=6}.\n"
                "- **Use Cases**: Suited for SELU activation and self-normalizing networks. :contentReference[oaicite:7]{index=7}\n")

    # Orthogonal Initialization
    blog.append("## Orthogonal Initialization\n"
                "- **Description**: Initializes weights from an orthogonal matrix—multiplied by gain if needed :contentReference[oaicite:8]{index=8}.\n"
                "- **Use Cases**: Effective in deep or recurrent networks to preserve gradient magnitude. :contentReference[oaicite:9]{index=9}\n")

    # Advanced Techniques
    blog.append("## Advanced and Newer Techniques\n")

    blog.append("- **Fixup Initialization**: Designed for very deep residual networks without batch normalization. Rescales typical initialization for stability—even up to 10,000 layers. :contentReference[oaicite:10]{index=10}\n")

    blog.append("- **Sinusoidal Initialization**: A deterministic, structured approach using sinusoidal weight patterns. Demonstrated ~4.8% better accuracy and 20.9% faster convergence in CNNs, transformers, and language models. :contentReference[oaicite:11]{index=11}\n")

    blog.append("- **Data-Driven Initialization**: Uses data insights—for instance, PCA-based filter initialization or pre-trained weights. Offers faster convergence but depends on data quality. :contentReference[oaicite:12]{index=12}\n")

    blog.append("- **Chaotic-Based Initialization**: Leverages chaos theory (e.g. logistic maps) for diverse initial weights—used in signal processing and complex modeling domains. :contentReference[oaicite:13]{index=13}\n")

    blog.append("- **Other Methods**: Novel strategies like mutual-information maximization, meta-heuristic initialization (e.g., genetic algorithms), and biologically inspired distributions are being explored. :contentReference[oaicite:14]{index=14}\n")

    blog.append("## Summary Table\n"
                "| Initializer | Best For | Purpose |\n"
                "|-------------|----------|---------|\n"
                "| Xavier (Glorot) | Sigmoid, tanh | Preserve variance across layers |\n"
                "| He (Kaiming) | ReLU and variants | Maintain gradient flow in deep nets |\n"
                "| LeCun | SELU, self-normalizing nets | Stability with specific activations |\n"
                "| Orthogonal | Deep / recurrent networks | Prevent gradient vanishing/exploding |\n"
                "| Fixup | Very deep residual nets w/o BN | Stable training without normalization |\n"
                "| Sinusoidal | Modern architectures | Structured init for faster convergence |\n"
                "| Data-Driven / Chaotic etc. | Specialized domains | Enhanced convergence or diversity |\n")

    return "\n".join(blog)



def generate_optimizer_blog():
    """
    Returns a formatted Markdown blog post summarizing common optimizers,
    their best use cases, and practical insights.
    """
    sections = []

    sections.append("# Understanding Optimizers: Use Cases & In Practice\n")
    sections.append("Optimizers are the backbone of model training—they guide how weights get updated, influencing **convergence speed**, **stability**, and ultimately **model performance**.\n")

    # SGD & Variants
    sections.append("## 1. Stochastic Gradient Descent (SGD) & Momentum Variants\n")
    sections.append("- **SGD**: Works well for large datasets and streaming/online learning (e.g., recommendation systems). :contentReference[oaicite:0]{index=0}\n")
    sections.append("- **Momentum / Nesterov**: Helps navigate noisy or rugged loss landscapes (e.g., deep networks, RNNs). :contentReference[oaicite:1]{index=1}\n")
    sections.append("- **Use Case Tip**: In computer vision, training CNNs with SGD + momentum often yields better generalization than Adam; a common strategy is to start with Adam for speed and switch to SGD for final tuning. :contentReference[oaicite:2]{index=2}\n")

    # Adaptive: Adam, RMSprop, AdaGrad etc.
    sections.append("## 2. Adaptive Optimizers: Adam, RMSprop, AdaGrad, Others\n")
    sections.append("- **AdaGrad**: Great for sparse data (e.g., NLP with rare features); adapts learning rates per parameter but can decay too quickly. :contentReference[oaicite:3]{index=3}\n")
    sections.append("- **RMSprop**: Handles non-stationary objectives like in RNNs or reinforcement learning; smooths oscillations by scaling gradients. :contentReference[oaicite:4]{index=4}\n")
    sections.append("- **Adam**: Combines momentum and RMSprop; widely used for image & NLP tasks thanks to its adaptability and minimal tuning. :contentReference[oaicite:5]{index=5}\n")
    sections.append("- **AdamW / Nadam**: Weight-decayed or Nesterov-accelerated versions, useful in fine-tuning transformers or complex models. :contentReference[oaicite:6]{index=6}\n")

    # Domain-specific use cases
    sections.append("## 3. Domain-Specific Use Cases\n")
    sections.append("- **Computer Vision (CNNs, GANs, Image Classification)**: SGD with momentum or Adam; RMSprop sometimes used for unstable GAN training. :contentReference[oaicite:7]{index=7}\n")
    sections.append("- **Natural Language Processing (RNNs, Transformers)**: Adam or Nadam for stable learning on sparse or deep architectures. :contentReference[oaicite:8]{index=8}\n")
    sections.append("- **Reinforcement Learning**: RMSprop or Adam for noisy, non-stationary loss surfaces. :contentReference[oaicite:9]{index=9}\n")
    sections.append("- **Regression / Tabular Problems**: SGD for simplicity or Adam when tuning sensitivity is a concern. :contentReference[oaicite:10]{index=10}\n")
    sections.append("- **Transfer Learning / Fine-Tuning**: Adam with low learning rate, or SGD for precise fine-tuning. :contentReference[oaicite:11]{index=11}\n")
    sections.append("- **Financial Forecasting / Sparse Time Series**: AdaGrad, Nadam handle sparse, noisy features gracefully. :contentReference[oaicite:12]{index=12}\n")
    sections.append("- **Healthcare / Real-Time Analytics**: Adadelta or FTRL for real-time model updates and robustness. :contentReference[oaicite:13]{index=13}\n")

    # Practical insights from community
    sections.append("## 4. Insights from the Field\n")
    sections.append("> “Adam converges quickly—even in 3–5 epochs—and is less sensitive to learning rate, but SGD may uncover solutions with better generalization.” :contentReference[oaicite:14]{index=14}\n")
    sections.append("> “I used to default to Adam, but switching to RMSprop immediately fixed convergence issues on my project.” :contentReference[oaicite:15]{index=15}\n")

    # Concluding summary
    sections.append("\n##  Summary Table\n")
    sections.append("| Optimizer       | Best For                              | Notes |\n")
    sections.append("|-----------------|----------------------------------------|-------|\n")
    sections.append("| SGD (+ momentum) | Large-scale CV, fine-tuning            | Strong generalization, slower convergence |\n")
    sections.append("| Adam            | Fast convergence, NLP, Transformers    | Adaptive, low tuning, higher memory usage |\n")
    sections.append("| RMSprop         | RL, RNNs, non-stationary tasks         | Smooths training, handles noise well |\n")
    sections.append("| AdaGrad         | Sparse features, NLP, recommendation   | Per-parameter adaptivity, can decay too fast |\n")
    sections.append("| Nadam / AdamW   | Transformer fine-tuning, regularized training | Enhanced convergence behavior |\n")

    sections.append("\nChoosing the right optimizer and hyperparameters often comes down to experimentation & domain context. Start with Adam for rapid prototyping, then tune or switch based on your model’s performance and stability.")

    return "\n".join(sections)


def activation_pooling_pairings():
    import pandas as pd

    data = [
        {
            "Activation Function": "ReLU",
            "Pooling Type": "Max Pooling",
            "Why It Works": "Highlights strongest positive features",
            "Typical Use Cases": "CNNs for image recognition"
        },
        {
            "Activation Function": "Leaky ReLU",
            "Pooling Type": "Max Pooling",
            "Why It Works": "Preserves small negative activations + strong features",
            "Typical Use Cases": "Deep CNNs avoiding dead neurons"
        },
        {
            "Activation Function": "Sigmoid / Tanh",
            "Pooling Type": "Average Pooling",
            "Why It Works": "Smooths bounded activations",
            "Typical Use Cases": "Classification, sentiment analysis"
        },
        {
            "Activation Function": "Sigmoid / Tanh",
            "Pooling Type": "Stochastic Pooling",
            "Why It Works": "Bounded activations + probabilistic sampling",
            "Typical Use Cases": "Regularized models"
        },
        {
            "Activation Function": "ELU",
            "Pooling Type": "Mixed (Max + Average)",
            "Why It Works": "Captures prominent and contextual features",
            "Typical Use Cases": "Complex image recognition tasks"
        },
        {
            "Activation Function": "Softmax",
            "Pooling Type": "Global Average Pooling",
            "Why It Works": "Summarizes spatial info for probability output",
            "Typical Use Cases": "Final layer in classification networks"
        }
    ]

    df = pd.DataFrame(data)
    st.subheader("📌 Activation Function & Pooling Pairings")
    st.dataframe(df)

def gemini_prompt_response():
    import streamlit as st
    import google.generativeai as genai

    # ✅ Your Gemini API key
    GEMINI_API_KEY = "AIzaSyAH2sGC7odowiYLkj8IQwAd6yXCD5H3JdU"

    try:
        # Configure Gemini API
        genai.configure(api_key=GEMINI_API_KEY)

        # Title
        st.markdown("### 💬 Gemini AI Prompt Generator")

        # Inputs
        main_prompt = st.text_area("📝 Enter your main prompt:")
        related_info = st.text_input("📌 Enter any related information:")

        # Action button
        if st.button("🚀 Generate Response"):
            if not main_prompt.strip():
                st.warning("⚠️ Please enter a main prompt.")
                return

            final_prompt = f"{main_prompt}\n\nAdditional context: {related_info}" if related_info else main_prompt
            
            with st.spinner("🤖 Generating response..."):
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content(final_prompt)

            # Output
            st.markdown("### 📜 Gemini Response")
            st.write(response.text)

    except Exception as e:
        st.error(f"❌ Error generating response: {e}")

