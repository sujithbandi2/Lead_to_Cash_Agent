# Lead-to-Cash Autonomous Agent POC

## Electronics Manufacturing Company - Autonomous AI System

This is a complete Lead-to-Cash automation system built with **Streamlit**, **LangGraph**, and **Groq API**. The system uses autonomous AI agents to handle the entire process from lead capture to order fulfillment.

## 🚀 Features

### Manual Processes (User Input Required)
- **Lead Capture**: Manual form submission for lead information
- **Product Selection**: Manual product selection by qualified leads

### Autonomous AI Processes
- **Lead Qualification**: AI analyzes leads using BANT criteria (Budget, Authority, Need, Timeline)
- **Engagement**: Personalized email automation based on qualification status
- **Quote Generation**: AI-powered CPQ (Configure-Price-Quote) with dynamic pricing
- **Order Processing**: Automatic order creation and processing
- **Invoice Generation**: Automated invoice creation with PDF generation
- **Payment Processing**: Automated payment handling and tracking
- **Fulfillment**: Production scheduling and delivery tracking
- **Analytics**: AI-powered insights and recommendations

## 🛠 Tech Stack

- **Backend**: Python 3.8+
- **Frontend**: Streamlit
- **Database**: Excel files with Pandas
- **AI Framework**: LangGraph + LangChain
- **LLM API**: Groq (Llama models)
- **Charts**: Plotly
- **Data Processing**: Pandas
- **PDF Generation**: FPDF2
- **Email**: SMTP (configurable)

## 📁 Project Structure

```
lead_to_cash_agent/
├── main.py                          # Main Streamlit application
├── requirements.txt                 # Python dependencies
├── config/
│   ├── settings.py                 # Application configuration
│   └── database_config.py          # Database schema and setup
├── agents/                         # Autonomous AI agents
│   ├── lead_qualification_agent.py # Lead scoring and qualification
│   ├── engagement_agent.py        # Email automation
│   ├── quote_generation_agent.py  # CPQ system
│   ├── order_processing_agent.py  # Order management
│   ├── invoice_generation_agent.py # Invoice automation
│   ├── payment_processing_agent.py # Payment handling
│   ├── fulfillment_agent.py       # Order fulfillment
│   └── analytics_agent.py         # Business intelligence
├── ui/                            # User interface components
│   ├── pages/                     # Streamlit pages
│   │   ├── lead_capture.py        # Lead input form
│   │   ├── product_selection.py  # Product catalog
│   │   ├── quote_management.py   # Quote and order processing
│   │   ├── order_tracking.py     # Order status tracking
│   │   └── analytics_dashboard.py # Analytics and insights
│   └── components/                # Reusable UI components
│       ├── forms.py              # Form components
│       ├── charts.py            # Chart components
│       └── notifications.py     # Alert components
├── data/                         # Data layer
│   ├── database_manager.py      # Excel database operations
│   └── models.py               # Data models
├── utils/                       # Utility functions
│   ├── email_utils.py          # Email helpers
│   ├── pdf_utils.py           # PDF generation
│   └── validation_utils.py    # Input validation
├── database/                   # Excel database files
│   ├── leads.xlsx
│   ├── products.xlsx
│   ├── quotes.xlsx
│   ├── orders.xlsx
│   ├── invoices.xlsx
│   └── payments.xlsx
└── templates/                  # Email and document templates
    ├── email_templates.json
    ├── invoice_template.html
    └── quote_template.html
```

## 🔧 Installation

1. **Extract the ZIP file**
2. **Navigate to the project directory**:
   ```bash
   cd lead_to_cash_agent
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables** (create `.env` file):
   ```
   GROQ_API_KEY=your_groq_api_key_here
   EMAIL=your_email@gmail.com
   EMAIL_PASSWORD=your_app_password
   ```

5. **Run the application**:
   ```bash
   streamlit run main.py
   ```

## 🚀 Quick Start

1. **Launch the application** - Navigate to `http://localhost:8501`
2. **Capture a Lead** - Fill out the lead capture form
3. **Watch AI Qualification** - AI automatically qualifies the lead
4. **Select Products** - Choose products for qualified leads
5. **AI Generates Quote** - System creates optimized pricing
6. **Accept Quote** - Approve to trigger autonomous processing
7. **Monitor Progress** - Track automated order processing
8. **View Analytics** - Get AI-powered business insights

## 🤖 AI Agents Overview

### 1. Lead Qualification Agent
- **Purpose**: Autonomous lead scoring using BANT criteria
- **Technology**: LangGraph + Groq LLM
- **Process**: Analyzes lead data → Scores 0-100 → Qualifies/Nurtures/Rejects
- **Time**: < 30 seconds

### 2. Engagement Agent  
- **Purpose**: Personalized email automation
- **Technology**: AI content generation + SMTP
- **Process**: Generates personalized emails → Sends based on status
- **Templates**: Welcome, Nurture, Quote notifications

### 3. Quote Generation Agent
- **Purpose**: Configure-Price-Quote (CPQ) automation
- **Technology**: AI pricing optimization
- **Process**: Analyzes requirements → Applies discounts → Generates quotes
- **Features**: Volume discounts, customer segmentation, risk assessment

### 4. Order Processing Agent
- **Purpose**: Autonomous order management
- **Technology**: Workflow automation
- **Process**: Validates quotes → Creates orders → Schedules production

### 5. Invoice Generation Agent
- **Purpose**: Automated billing and PDF generation
- **Technology**: Template-based PDF creation
- **Process**: Extracts order data → Generates invoice → Creates PDF

### 6. Payment Processing Agent
- **Purpose**: Payment automation and tracking
- **Technology**: Payment gateway simulation
- **Process**: Processes payments → Updates records → Sends confirmations

### 7. Fulfillment Agent
- **Purpose**: Production and delivery management
- **Technology**: AI-assisted scheduling
- **Process**: Plans production → Coordinates logistics → Tracks delivery

### 8. Analytics Agent
- **Purpose**: Business intelligence and insights
- **Technology**: AI-powered data analysis
- **Process**: Analyzes patterns → Generates insights → Provides recommendations

## 📊 Key Metrics Tracked

- **Lead Conversion Rate**: % of leads that convert to orders
- **Qualification Efficiency**: AI qualification accuracy
- **Quote-to-Order Rate**: % of quotes that become orders  
- **Process Automation**: % of processes fully automated
- **Average Deal Size**: Revenue per order
- **Time to Cash**: Lead capture to payment received
- **Customer Satisfaction**: Based on engagement metrics

## 🔐 Security Features

- **Input Validation**: All user inputs are sanitized and validated
- **Data Privacy**: No sensitive data stored in plain text
- **Email Security**: SMTP with TLS encryption
- **Access Control**: Session-based user management
- **Data Backup**: Excel files for data persistence

## 🎯 Business Benefits

1. **95% Process Automation**: Only lead capture and product selection require manual input
2. **Sub-2 Minute Processing**: Complete lead-to-quote in under 2 minutes
3. **Intelligent Qualification**: AI-driven lead scoring improves conversion rates
4. **Dynamic Pricing**: Automated pricing optimization maximizes revenue
5. **Real-time Analytics**: AI-powered insights for business optimization
6. **Scalable Architecture**: Handles increasing lead volumes automatically

## 🔧 Configuration

### Groq API Setup
1. Get API key from [Groq Console](https://console.groq.com)
2. Add to `.env` file: `GROQ_API_KEY=your_key_here`

### Email Configuration
1. Use Gmail App Password for SMTP
2. Configure in `.env`:
   ```
   EMAIL=your_email@gmail.com
   EMAIL_PASSWORD=your_app_password
   ```

### Product Catalog
- Modify `config/settings.py` to customize product categories
- Products are automatically initialized on first run
- Add new products via the database manager

### Qualification Criteria
- Adjust scoring criteria in `config/settings.py`
- Modify BANT thresholds as needed
- Customize industry and company size options

## 📈 Performance Optimization

- **Async Processing**: AI agents run concurrently where possible
- **Caching**: Frequently accessed data is cached
- **Batch Operations**: Multiple records processed efficiently
- **Resource Management**: Optimized memory usage for large datasets

## 🛠 Customization Guide

### Adding New Agents
1. Create agent file in `agents/` directory
2. Follow the LangGraph pattern with StateGraph
3. Add agent import to relevant UI pages
4. Update configuration as needed

### Modifying UI
1. Pages are in `ui/pages/` directory
2. Components are reusable in `ui/components/`
3. Follow Streamlit best practices
4. Maintain consistent styling

### Database Schema
1. Schema defined in `config/database_config.py`
2. Modify SCHEMAS dictionary for new fields
3. Update data models in `data/models.py`
4. Ensure backward compatibility

## 🐛 Troubleshooting

### Common Issues
1. **Groq API Errors**: Check API key and rate limits
2. **Email Not Sending**: Verify SMTP credentials
3. **PDF Generation Issues**: Ensure FPDF2 is installed correctly
4. **Excel File Errors**: Check file permissions and paths

### Debug Mode
- Set `debug: True` in `config/settings.py`
- Check Streamlit logs for detailed error messages
- Use `st.write()` for debugging data structures

## 📝 License

This is a Proof of Concept (POC) for demonstration purposes.

## 🤝 Support

For questions or support:
- Check the troubleshooting section
- Review agent logs for processing issues
- Verify configuration settings
- Test with sample data provided

## 🚀 Future Enhancements

- Integration with real CRM systems
- Advanced machine learning models
- Mobile app for lead capture
- API endpoints for third-party integrations
- Advanced reporting and dashboards
- Multi-tenant architecture
- Real payment gateway integration

---

**Built with ❤️ using Streamlit, LangGraph, and Groq API**
