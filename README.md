# Truth Weaver

**AI Detective for Audio Analysis**

Truth Weaver is an innovative AI-powered platform designed to analyze multiple audio testimonies, transcribe them, detect contradictions, and infer the most likely truth. Originally a static HTML site, it has been completely redesigned into a modern, dynamic web application using React, Tailwind CSS, and Framer Motion for a smooth, responsive, and engaging user experience.

---

## Features

- **Modern Responsive UI:** Built with React and styled using Tailwind CSS for a sleek, professional look.
- **Smooth Animations:** Framer Motion powers smooth page transitions, hover effects, and interactive UI elements.
- **Sticky Navbar:** Responsive navigation with active link highlighting and a mobile hamburger menu.
- **Landing Page:** Eye-catching hero section with gradient background and call-to-action button.
- **Drag-and-Drop Upload:** Intuitive file upload with drag-and-drop support, progress indicators, and loading animations.
- **Dynamic Results:** Animated cards displaying transcription, contradiction detection, and truth inference results with collapsible detailed sections.
- **Additional Pages:** About, Documentation, and Contact pages with clean layouts and modern input forms.
- **Dark/Light Theme:** Toggle between professional dark and light modes with smooth transitions.
- **Backend Integration:** Flask backend handles audio uploads, transcription via OpenAI Whisper, and transcript management.
- **Jupyter Notebook Demo:** Interactive notebook showcasing the project overview and UI previews.

---

## Project Structure

- `frontend/` - React frontend application with all UI components and pages.
- `main.py` - Flask backend server handling file uploads and transcription.
- `Templates/` - Legacy HTML templates (to be deprecated).
- `static/` - Static assets including CSS and uploads.
- `src/preprocess/` - Python modules for contradiction detection and claim extraction.
- `outputs/` - Generated transcripts and analysis outputs.
- `Truth_Weaver_Demo.ipynb` - Jupyter notebook demo (to be created).

---

## Setup and Running

### Backend

1. Ensure Python 3.8+ is installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your OpenAI API key in environment variables:
   ```bash
   export OPENAI_API_KEY="your_api_key_here"
   ```
4. Run the Flask server:
   ```bash
   python main.py
   ```

### Frontend

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the React development server:
   ```bash
   npm start
   ```
4. Open your browser at [http://localhost:3000](http://localhost:3000)

---

## Usage

- Use the landing page to navigate through the app.
- Upload audio files via the Upload page using drag-and-drop or file selection.
- View dynamic analysis results on the Results page.
- Explore About, Documentation, and Contact pages for more information.

---

## Future Improvements

- Complete backend API integration for full React frontend functionality.
- Enhance contradiction detection and truth inference algorithms.
- Add user authentication and session management.
- Deploy the app on cloud platforms for public access.

---

## License

This project is licensed under the MIT License.

---

## Contact

For questions or contributions, please contact the development team via the Contact page.
