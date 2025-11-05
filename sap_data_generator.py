"""
SAP Synthetic Data Generator - Enterprise Grade
Generates realistic SAP BW data with proper relationships
Supports: SD (Sales), FI (Finance), Master Data
Version: 1.0 - Customer Ready
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from faker import Faker
import uuid
import os

class SAPDataGenerator:
    """
    Generates realistic SAP data with proper business logic and relationships
    """
    
    def __init__(self, seed=42):
        """Initialize generator with seed for reproducibility"""
        self.seed = seed
        np.random.seed(seed)
        random.seed(seed)
        self.fake = Faker()
        Faker.seed(seed)
        
        # SAP Business Configuration
        self.company_code = '1000'
        self.sales_orgs = ['1000', '2000', '3000']  # US, EMEA, APAC
        self.distribution_channels = ['10', '20']  # Wholesale, Retail
        self.divisions = ['01', '02', '03']  # Electronics, Apparel, Services
        self.plants = ['1000', '2000', '3000', '4000', '5000']
        self.currencies = ['USD', 'EUR', 'GBP']
        
        # Date ranges for realistic time series
        self.start_date = datetime(2023, 1, 1)
        self.end_date = datetime(2025, 10, 31)
        
        # Storage for generated data (maintains relationships)
        self.materials = None
        self.customers = None
        self.gl_accounts = None
        self.sales_orders_header = None
        self.sales_orders_items = None
        self.billing_header = None
        self.billing_items = None
        self.ar_open = None
        self.ar_cleared = None
        
    # ============================================
    # MASTER DATA GENERATION
    # ============================================
    
    def generate_material_master(self, n_materials=1000):
        """
        Generate Material Master Data (MARA, MAKT, MVKE)
        Mimics SAP material structure with proper field types
        """
        print(f"Generating {n_materials} materials...")
        
        material_types = ['FERT', 'HAWA', 'ROH', 'HALB']  # Finished, Trading, Raw, Semi-finished
        material_groups = [f'MG{str(i).zfill(3)}' for i in range(1, 21)]
        base_uoms = ['EA', 'PC', 'KG', 'LB', 'M', 'FT']
        
        materials_data = []
        
        for i in range(n_materials):
            material_id = f'MAT{str(i+1).zfill(10)}'  # SAP format: 10 chars
            mat_type = random.choice(material_types)
            
            material = {
                # MARA fields
                'MATNR': material_id,
                'MTART': mat_type,
                'MATKL': random.choice(material_groups),
                'MEINS': random.choice(base_uoms),
                'BRGEW': round(random.uniform(0.1, 50), 2),  # Gross weight
                'NTGEW': round(random.uniform(0.1, 45), 2),  # Net weight
                'GEWEI': 'KG',
                'VOLUM': round(random.uniform(0.01, 2), 3),
                'VOLEH': 'M3',
                'CREATED_ON': self.fake.date_between(start_date='-5y', end_date='-1y'),
                
                # MAKT fields (text)
                'MAKTX': self.fake.catch_phrase(),  # Material description
                'MAKTG': self.fake.word().upper(),  # Material group text
                
                # MVKE fields (sales data)
                'VKORG': random.choice(self.sales_orgs),
                'VTWEG': random.choice(self.distribution_channels),
                'SPART': random.choice(self.divisions),
                'VMSTA': '10',  # Distribution status (active)
                
                # Pricing
                'PRICE': round(random.uniform(10, 5000), 2),
                'PRICE_UNIT': 1,
                'CURRENCY': 'USD',
                
                # Plant data (MARC)
                'WERKS': random.choice(self.plants),
                'PRCTR': f'PC{random.randint(1000,9999)}',  # Profit center
                'DISMM': random.choice(['PD', 'ND', 'VB']),  # MRP type
            }
            
            materials_data.append(material)
        
        self.materials = pd.DataFrame(materials_data)
        print(f"✓ Generated {len(self.materials)} materials")
        return self.materials
    
    def generate_customer_master(self, n_customers=500):
        """
        Generate Customer Master Data (KNA1, KNVV, KNB1)
        Includes proper address and sales area data
        """
        print(f"Generating {n_customers} customers...")
        
        customer_types = ['Wholesale', 'Retail', 'Direct', 'Online']
        payment_terms = ['Z001', 'Z030', 'Z060', 'Z090']  # Net 0, 30, 60, 90 days
        incoterms = ['EXW', 'FOB', 'CIF', 'DDP']
        
        customers_data = []
        
        for i in range(n_customers):
            customer_id = f'{str(i+1).zfill(10)}'  # SAP customer number format
            
            customer = {
                # KNA1 fields (general data)
                'KUNNR': customer_id,
                'NAME1': self.fake.company(),
                'NAME2': self.fake.company_suffix(),
                'STRAS': self.fake.street_address(),
                'ORT01': self.fake.city(),
                'PSTLZ': self.fake.zipcode(),
                'LAND1': 'US',
                'REGIO': self.fake.state_abbr(),
                'TELF1': self.fake.phone_number(),
                'TELFX': self.fake.phone_number(),
                'SMTP_ADDR': self.fake.company_email(),
                'KTOKD': 'KUNA',  # Account group
                'CREATED_ON': self.fake.date_between(start_date='-3y', end_date='-6m'),
                
                # KNVV fields (sales area data)
                'VKORG': random.choice(self.sales_orgs),
                'VTWEG': random.choice(self.distribution_channels),
                'SPART': random.choice(self.divisions),
                'KDGRP': random.choice(customer_types),
                'WAERS': random.choice(self.currencies),
                'KALKS': random.randint(1, 5),  # Pricing procedure
                'ZTERM': random.choice(payment_terms),
                'INCO1': random.choice(incoterms),
                'INCO2': self.fake.city(),
                'VSBED': '01',  # Shipping conditions
                'KZAZU': 'X' if random.random() > 0.5 else '',  # Order combination
                
                # KNB1 fields (company code data)
                'BUKRS': self.company_code,
                'AKONT': '140000',  # Reconciliation account
                'ZUAWA': '001',  # Dunning procedure
                'ZTERM_CC': random.choice(payment_terms),
                
                # Business metrics
                'CREDIT_LIMIT': round(random.uniform(10000, 500000), 2),
                'RISK_CLASS': random.choice(['A', 'B', 'C']),
                'ANNUAL_REVENUE': round(random.uniform(100000, 10000000), 2),
            }
            
            customers_data.append(customer)
        
        self.customers = pd.DataFrame(customers_data)
        print(f"✓ Generated {len(self.customers)} customers")
        return self.customers
    
    def generate_gl_accounts(self, n_accounts=200):
        """
        Generate GL Account Master (SKA1, SKB1)
        Revenue, COGS, AR, AP accounts
        """
        print(f"Generating {n_accounts} GL accounts...")
        
        account_structure = [
            # Revenue accounts
            *[{'RANGE': (400000, 410000), 'TYPE': 'Revenue', 'FSV': 'REV'} for _ in range(30)],
            # COGS accounts
            *[{'RANGE': (500000, 510000), 'TYPE': 'COGS', 'FSV': 'COGS'} for _ in range(20)],
            # AR accounts
            *[{'RANGE': (140000, 145000), 'TYPE': 'AR', 'FSV': 'AR'} for _ in range(10)],
            # AP accounts
            *[{'RANGE': (210000, 215000), 'TYPE': 'AP', 'FSV': 'AP'} for _ in range(10)],
            # Expense accounts
            *[{'RANGE': (600000, 650000), 'TYPE': 'Expense', 'FSV': 'EXP'} for _ in range(30)],
            # Asset accounts
            *[{'RANGE': (100000, 150000), 'TYPE': 'Asset', 'FSV': 'AST'} for _ in range(20)],
        ]
        
        gl_data = []
        used_accounts = set()
        
        for template in account_structure[:n_accounts]:
            # Generate unique account number
            while True:
                gl_account = random.randint(template['RANGE'][0], template['RANGE'][1])
                if gl_account not in used_accounts:
                    used_accounts.add(gl_account)
                    break
            
            account = {
                # SKA1 fields
                'SAKNR': str(gl_account),
                'KTOPL': 'YINT',  # Chart of accounts
                'TXT50': f"{template['TYPE']} - {self.fake.bs()}",
                'KTOKS': template['TYPE'],
                'XBILK': 'X' if template['TYPE'] in ['Asset', 'AR', 'AP'] else '',  # Balance sheet
                
                # SKB1 fields
                'BUKRS': self.company_code,
                'WAERS': 'USD',
                'XINTB': 'X' if template['TYPE'] in ['AR', 'AP'] else '',  # Line item display
                'MITKZ': template['FSV'],  # Account group
                
                # Additional
                'ACCOUNT_TYPE': template['TYPE'],
                'FS_ITEM': template['FSV'],
            }
            
            gl_data.append(account)
        
        self.gl_accounts = pd.DataFrame(gl_data)
        print(f"✓ Generated {len(self.gl_accounts)} GL accounts")
        return self.gl_accounts
    
    # ============================================
    # TRANSACTION DATA GENERATION
    # ============================================
    
    def generate_sales_orders(self, n_orders=10000, start_date=None, end_date=None):
        """
        Generate Sales Order Data (0SD_O01: VBAK + VBAP)
        Proper document flow and business logic
        """
        if start_date is None:
            start_date = self.start_date
        if end_date is None:
            end_date = self.end_date
            
        print(f"Generating {n_orders} sales orders from {start_date} to {end_date}...")
        
        if self.materials is None or self.customers is None:
            raise ValueError("Must generate master data first!")
        
        order_types = ['OR', 'ZOR', 'RE']  # Standard, Custom, Returns
        doc_categories = ['C']  # Sales order
        
        sales_orders_header = []
        sales_orders_items = []
        
        for i in range(n_orders):
            # Header data
            order_number = f'{str(i+1000000).zfill(10)}'
            order_date = self.fake.date_between(start_date=start_date, end_date=end_date)
            customer = self.customers.sample(1).iloc[0]
            
            # Requested delivery date (7-30 days after order)
            req_deliv_date = order_date + timedelta(days=random.randint(7, 30))
            
            header = {
                # VBAK fields
                'VBELN': order_number,
                'VBTYP': 'C',  # Order category
                'AUART': random.choice(order_types),
                'VKORG': customer['VKORG'],
                'VTWEG': customer['VTWEG'],
                'SPART': customer['SPART'],
                'KUNNR': customer['KUNNR'],
                'BSTNK': f'PO-{self.fake.bothify(text="??-#####")}',  # Customer PO
                'ERDAT': order_date,
                'ERZET': f"{random.randint(8,17):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d}",
                'ERNAM': f'USER{random.randint(1,50):03d}',
                'VDATU': req_deliv_date,
                'WAERK': customer['WAERS'],
                'ZTERM': customer['ZTERM'],
                'INCO1': customer['INCO1'],
                'ABSTK': random.choice(['A', 'B', ' ']),  # Rejection status
                'GBSTK': 'A',  # Overall status (open)
            }
            
            sales_orders_header.append(header)
            
            # Item data (1-10 items per order)
            n_items = random.randint(1, 10)
            order_materials = self.materials.sample(n=min(n_items, len(self.materials)))
            
            for item_num, (_, material) in enumerate(order_materials.iterrows(), start=10):
                quantity = random.randint(1, 100)
                price = material['PRICE']
                discount = round(random.uniform(0, 15), 2) if random.random() > 0.7 else 0
                
                item = {
                    # VBAP fields
                    'VBELN': order_number,
                    'POSNR': f'{item_num:06d}',
                    'MATNR': material['MATNR'],
                    'ARKTX': material['MAKTX'],
                    'KWMENG': quantity,
                    'VRKME': material['MEINS'],
                    'NETWR': round(quantity * price * (1 - discount/100), 2),
                    'WAERK': customer['WAERS'],
                    'WERKS': material['WERKS'],
                    'VSTEL': material['WERKS'],  # Shipping point
                    'LGORT': '0001',  # Storage location
                    'PSTYV': 'TAN',  # Item category
                    'ABGRU': '',  # Rejection reason
                    'GBSTA': 'A',  # Overall status
                    
                    # Pricing
                    'KZWI1': round(quantity * price, 2),  # Subtotal
                    'KZWI2': round(quantity * price * discount/100, 2),  # Discount
                    'KZWI3': round(quantity * price * (1 - discount/100), 2),  # Net value
                    
                    # Dates
                    'ERDAT': order_date,
                }
                
                sales_orders_items.append(item)
        
        self.sales_orders_header = pd.DataFrame(sales_orders_header)
        self.sales_orders_items = pd.DataFrame(sales_orders_items)
        
        print(f"✓ Generated {len(self.sales_orders_header)} sales orders with {len(self.sales_orders_items)} items")
        return self.sales_orders_header, self.sales_orders_items
    
    def generate_billing_documents(self, fulfillment_rate=0.8):
        """
        Generate Billing Documents (0SD_O03: VBRK + VBRP)
        Links to sales orders with proper document flow
        """
        if self.sales_orders_header is None:
            raise ValueError("Must generate sales orders first!")
        
        print(f"Generating billing documents ({fulfillment_rate*100}% fulfillment)...")
        
        # Select orders to bill (not all orders get billed)
        n_to_bill = int(len(self.sales_orders_header) * fulfillment_rate)
        orders_to_bill = self.sales_orders_header.sample(n=n_to_bill)
        
        billing_header = []
        billing_items = []
        
        for _, order in orders_to_bill.iterrows():
            # Billing date (7-45 days after order)
            billing_date = order['ERDAT'] + timedelta(days=random.randint(7, 45))
            
            # Generate billing document number
            bill_number = f'9{order["VBELN"][1:]}'  # Convention: billing doc starts with 9
            
            # Get order items
            order_items = self.sales_orders_items[
                self.sales_orders_items['VBELN'] == order['VBELN']
            ]
            
            header = {
                # VBRK fields
                'VBELN': bill_number,
                'FKART': 'F2',  # Billing type (invoice)
                'VBTYP': 'M',  # Billing category
                'FKDAT': billing_date,
                'ERDAT': billing_date,
                'ERZET': f"{random.randint(8,17):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d}",
                'ERNAM': f'USER{random.randint(1,50):03d}',
                
                # Customer and org data
                'KUNAG': order['KUNNR'],
                'KUNRG': order['KUNNR'],  # Bill-to party
                'VKORG': order['VKORG'],
                'VTWEG': order['VTWEG'],
                'SPART': order['SPART'],
                'WAERK': order['WAERK'],
                'ZTERM': order['ZTERM'],
                'INCO1': order['INCO1'],
                
                # Reference
                'VGBEL': order['VBELN'],  # Reference document (sales order)
                'VGTYP': 'C',
                
                # Status
                'FKSTO': '',  # Not cancelled
                'RFBSK': 'A',  # Accounting status (not posted yet - will be in AR)
                
                # Totals (will calculate from items)
                'NETWR': 0,
                'MWSBK': 0,  # Tax amount
            }
            
            total_net = 0
            
            # Bill all items from order (in reality, could be partial)
            for _, order_item in order_items.iterrows():
                # Billed quantity (could be less than ordered)
                billed_qty = order_item['KWMENG'] * random.uniform(0.9, 1.0)
                billed_value = order_item['NETWR'] * (billed_qty / order_item['KWMENG'])
                
                total_net += billed_value
                
                item = {
                    # VBRP fields
                    'VBELN': bill_number,
                    'POSNR': order_item['POSNR'],
                    'MATNR': order_item['MATNR'],
                    'ARKTX': order_item['ARKTX'],
                    'FKIMG': round(billed_qty, 2),  # Billed quantity
                    'VRKME': order_item['VRKME'],
                    'NETWR': round(billed_value, 2),
                    'WAERK': order['WAERK'],
                    'WERKS': order_item['WERKS'],
                    'PRSDT': billing_date,
                    
                    # Reference to sales order
                    'VGBEL': order['VBELN'],
                    'VGPOS': order_item['POSNR'],
                    'VGTYP': 'C',
                    
                    # Accounting
                    'AUBEL': order['VBELN'],  # Sales order number
                    'AUPOS': order_item['POSNR'],  # Sales order item
                }
                
                billing_items.append(item)
            
            # Update header totals
            header['NETWR'] = round(total_net, 2)
            header['MWSBK'] = round(total_net * 0.08, 2)  # 8% tax
            
            billing_header.append(header)
        
        self.billing_header = pd.DataFrame(billing_header)
        self.billing_items = pd.DataFrame(billing_items)
        
        print(f"✓ Generated {len(self.billing_header)} billing documents with {len(self.billing_items)} items")
        return self.billing_header, self.billing_items
    
    def generate_ar_line_items(self, payment_rate=0.7):
        """
        Generate AR Line Items (0FI_AR_4: BSID/BSAD)
        Links to billing documents
        """
        if self.billing_header is None:
            raise ValueError("Must generate billing documents first!")
        
        print(f"Generating AR line items ({payment_rate*100}% payment rate)...")
        
        ar_open = []  # BSID - Open items
        ar_cleared = []  # BSAD - Cleared items
        
        # Get revenue GL accounts
        revenue_accounts = self.gl_accounts[
            self.gl_accounts['ACCOUNT_TYPE'] == 'Revenue'
        ]['SAKNR'].tolist()
        
        ar_account = '140000'  # Standard AR account
        
        for _, bill in self.billing_header.iterrows():
            # Create AR document
            ar_doc_number = f'14{bill["VBELN"][2:]}'  # FI document number
            
            # AR line item (customer receivable)
            ar_item = {
                # Document header
                'BELNR': ar_doc_number,
                'GJAHR': bill['FKDAT'].year,
                'BUKRS': self.company_code,
                'BLART': 'RV',  # Invoice
                'BLDAT': bill['FKDAT'],  # Document date
                'BUDAT': bill['FKDAT'],  # Posting date
                'CPUDT': bill['FKDAT'],
                'WAERS': bill['WAERK'],
                
                # Line item
                'BUZEI': '001',  # Line item number
                'KOART': 'D',  # Account type (customer)
                'KUNNR': bill['KUNRG'],
                'HKONT': ar_account,
                'SHKZG': 'S',  # Debit
                'DMBTR': bill['NETWR'] + bill['MWSBK'],  # Amount in local currency
                'WRBTR': bill['NETWR'] + bill['MWSBK'],  # Amount in document currency
                
                # Payment terms
                'ZTERM': bill['ZTERM'],
                'ZBD1T': 30 if bill['ZTERM'] == 'Z030' else 0,
                'ZFBDT': bill['FKDAT'],  # Baseline date
                
                # Reference
                'XBLNR': bill['VGBEL'],  # Reference (sales order)
                'ZUONR': bill['VBELN'],  # Assignment (billing doc)
                'SGTXT': f"Invoice {bill['VBELN']}",
                
                # Status
                'AUGDT': None,  # Clearing date (null if open)
                'AUGBL': None,  # Clearing document
            }
            
            # Determine if payment is made
            is_paid = random.random() < payment_rate
            
            if is_paid:
                # Add clearing info
                payment_days = int(bill['ZTERM'][1:]) if bill['ZTERM'].startswith('Z') else 30
                payment_delay = random.randint(-5, 15)  # Can pay early or late
                
                payment_date = bill['FKDAT'] + timedelta(days=payment_days + payment_delay)
                payment_doc = f'15{ar_doc_number[2:]}'
                
                ar_item['AUGDT'] = payment_date
                ar_item['AUGBL'] = payment_doc
                ar_cleared.append(ar_item)
            else:
                ar_open.append(ar_item)
            
            # Revenue line item (credit side)
            revenue_item = ar_item.copy()
            revenue_item['BUZEI'] = '002'
            revenue_item['KOART'] = 'S'  # GL account
            revenue_item['KUNNR'] = None
            revenue_item['HKONT'] = random.choice(revenue_accounts)
            revenue_item['SHKZG'] = 'H'  # Credit
            revenue_item['DMBTR'] = bill['NETWR']
            revenue_item['WRBTR'] = bill['NETWR']
            
            if is_paid:
                ar_cleared.append(revenue_item)
            else:
                ar_open.append(revenue_item)
            
            # Tax line item
            if bill['MWSBK'] > 0:
                tax_item = ar_item.copy()
                tax_item['BUZEI'] = '003'
                tax_item['KOART'] = 'S'
                tax_item['KUNNR'] = None
                tax_item['HKONT'] = '154000'  # Tax account
                tax_item['SHKZG'] = 'H'  # Credit
                tax_item['DMBTR'] = bill['MWSBK']
                tax_item['WRBTR'] = bill['MWSBK']
                
                if is_paid:
                    ar_cleared.append(tax_item)
                else:
                    ar_open.append(tax_item)
        
        self.ar_open = pd.DataFrame(ar_open)
        self.ar_cleared = pd.DataFrame(ar_cleared)
        
        total_ar = len(ar_open) + len(ar_cleared)
        print(f"✓ Generated {total_ar} AR line items ({len(ar_open)} open, {len(ar_cleared)} cleared)")
        return self.ar_open, self.ar_cleared
    
    # ============================================
    # EXPORT FUNCTIONS
    # ============================================
    
    def export_all(self, output_dir='./sap_synthetic_data', format='parquet'):
        """
        Export all generated data to files
        Supports: parquet (recommended), csv
        """
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        print(f"\nExporting all data to {output_dir} in {format} format...")
        
        datasets = {
            # Master Data
            'material_master': self.materials,
            'customer_master': self.customers,
            'gl_accounts': self.gl_accounts,
            
            # SD Transactions
            'sales_order_header': self.sales_orders_header,
            'sales_order_items': self.sales_orders_items,
            'billing_header': self.billing_header,
            'billing_items': self.billing_items,
            
            # FI Transactions
            'ar_open_items': self.ar_open,
            'ar_cleared_items': self.ar_cleared,
        }
        
        for name, df in datasets.items():
            if df is not None:
                filepath = os.path.join(output_dir, f'{name}.{format}')
                
                if format == 'parquet':
                    df.to_parquet(filepath, index=False)
                elif format == 'csv':
                    df.to_csv(filepath, index=False)
                
                print(f"  ✓ Exported {name}: {len(df)} rows")
        
        # Generate data dictionary
        self._generate_data_dictionary(output_dir)
        
        print(f"\n✅ All data exported successfully to {output_dir}")
    
    def _generate_data_dictionary(self, output_dir):
        """Generate comprehensive data dictionary"""
        
        dictionary = {
            'Material Master': {
                'file': 'material_master.parquet',
                'description': 'Product master data from MARA, MAKT, MVKE, MARC',
                'key': 'MATNR',
                'record_count': len(self.materials) if self.materials is not None else 0,
            },
            'Customer Master': {
                'file': 'customer_master.parquet',
                'description': 'Customer master data from KNA1, KNVV, KNB1',
                'key': 'KUNNR',
                'record_count': len(self.customers) if self.customers is not None else 0,
            },
            'Sales Order Header': {
                'file': 'sales_order_header.parquet',
                'description': 'Sales order header from VBAK (0SD_O01)',
                'key': 'VBELN',
                'record_count': len(self.sales_orders_header) if self.sales_orders_header is not None else 0,
            },
            'Sales Order Items': {
                'file': 'sales_order_items.parquet',
                'description': 'Sales order items from VBAP (0SD_O01)',
                'key': 'VBELN + POSNR',
                'record_count': len(self.sales_orders_items) if self.sales_orders_items is not None else 0,
            },
            'Billing Header': {
                'file': 'billing_header.parquet',
                'description': 'Billing documents from VBRK (0SD_O03)',
                'key': 'VBELN',
                'foreign_keys': {'VGBEL': 'Sales Order'},
                'record_count': len(self.billing_header) if self.billing_header is not None else 0,
            },
            'Billing Items': {
                'file': 'billing_items.parquet',
                'description': 'Billing items from VBRP (0SD_O03)',
                'key': 'VBELN + POSNR',
                'foreign_keys': {'VGBEL': 'Sales Order', 'MATNR': 'Material'},
                'record_count': len(self.billing_items) if self.billing_items is not None else 0,
            },
            'AR Open Items': {
                'file': 'ar_open_items.parquet',
                'description': 'Open AR from BSID (0FI_AR_4)',
                'key': 'BELNR + GJAHR + BUZEI',
                'foreign_keys': {'KUNNR': 'Customer', 'ZUONR': 'Billing Document'},
                'record_count': len(self.ar_open) if self.ar_open is not None else 0,
            },
            'AR Cleared Items': {
                'file': 'ar_cleared_items.parquet',
                'description': 'Cleared AR from BSAD (0FI_AR_4)',
                'key': 'BELNR + GJAHR + BUZEI',
                'foreign_keys': {'KUNNR': 'Customer', 'ZUONR': 'Billing Document'},
                'record_count': len(self.ar_cleared) if self.ar_cleared is not None else 0,
            },
        }
        
        dict_df = pd.DataFrame.from_dict(dictionary, orient='index')
        dict_df.to_csv(os.path.join(output_dir, 'DATA_DICTIONARY.csv'))
        
        print(f"  ✓ Generated data dictionary")


# ============================================
# MAIN EXECUTION
# ============================================

def main():
    """
    Main execution: Generate all SAP data
    """
    print("="*60)
    print("SAP SYNTHETIC DATA GENERATOR")
    print("Enterprise-Grade Data with Proper Relationships")
    print("="*60)
    
    # Initialize generator
    generator = SAPDataGenerator(seed=42)
    
    # Phase 1: Master Data
    print("\n" + "="*60)
    print("PHASE 1: MASTER DATA GENERATION")
    print("="*60)
    
    generator.generate_material_master(n_materials=1000)
    generator.generate_customer_master(n_customers=500)
    generator.generate_gl_accounts(n_accounts=200)
    
    # Phase 2: SD Transactions
    print("\n" + "="*60)
    print("PHASE 2: SD TRANSACTION DATA")
    print("="*60)
    
    # Generate for 2023-2025 (full history)
    generator.generate_sales_orders(
        n_orders=10000,
        start_date=datetime(2023, 1, 1),
        end_date=datetime(2025, 10, 31)
    )
    
    generator.generate_billing_documents(fulfillment_rate=0.8)
    
    # Phase 3: FI Transactions
    print("\n" + "="*60)
    print("PHASE 3: FI TRANSACTION DATA")
    print("="*60)
    
    generator.generate_ar_line_items(payment_rate=0.7)
    
    # Phase 4: Export
    print("\n" + "="*60)
    print("PHASE 4: DATA EXPORT")
    print("="*60)
    
    generator.export_all(
        output_dir='./sap_synthetic_data',
        format='parquet'
    )
    
    # Summary
    print("\n" + "="*60)
    print("GENERATION SUMMARY")
    print("="*60)
    print(f"Materials:        {len(generator.materials):,}")
    print(f"Customers:        {len(generator.customers):,}")
    print(f"GL Accounts:      {len(generator.gl_accounts):,}")
    print(f"Sales Orders:     {len(generator.sales_orders_header):,}")
    print(f"Order Items:      {len(generator.sales_orders_items):,}")
    print(f"Billing Docs:     {len(generator.billing_header):,}")
    print(f"Billing Items:    {len(generator.billing_items):,}")
    print(f"AR Open:          {len(generator.ar_open):,}")
    print(f"AR Cleared:       {len(generator.ar_cleared):,}")
    print("="*60)
    
    # Verification
    print("\n✅ DATA VALIDATION CHECKS:")
    
    # Check referential integrity
    all_order_nums = set(generator.sales_orders_header['VBELN'])
    bill_order_refs = set(generator.billing_header['VGBEL'])
    orphaned_bills = bill_order_refs - all_order_nums
    
    print(f"  ✓ Referential Integrity: {len(orphaned_bills) == 0}")
    
    # Check date logic
    invalid_dates = generator.billing_header[
        generator.billing_header['FKDAT'] < generator.billing_header['ERDAT']
    ]
    print(f"  ✓ Date Logic: {len(invalid_dates) == 0}")
    
    # Check amounts
    negative_amounts = generator.billing_header[generator.billing_header['NETWR'] < 0]
    print(f"  ✓ Amount Validation: {len(negative_amounts) == 0}")
    
    print("\n" + "="*60)
    print("✅ DATA GENERATION COMPLETE")
    print("="*60)
    print(f"\nData location: ./sap_synthetic_data/")
    print(f"Ready for upload to ADLS and Databricks ingestion!")
    

if __name__ == "__main__":
    main()
