def import_youth_profiles(self, base_dir):
    """Import youth profiles from CSV"""
    csv_path = os.path.join(base_dir, 'youth_profiles.csv')
    
    if not os.path.exists(csv_path):
        self.stdout.write(self.style.ERROR(f"File not found: {csv_path}"))
        return
    
    try:
        df = pd.read_csv(csv_path)
        self.stdout.write(f"Found {len(df)} youth records")
        
        # Get or create admin user for registered_by field
        admin_user, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@intelliyouth.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        admin_user.set_password('admin123')
        admin_user.save()
        
        imported = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Calculate age from CSV (since birth_date is not in CSV)
                age = int(row['age']) if not pd.isna(row['age']) else 20
                
                # Calculate birth_date from age (approximate)
                from datetime import datetime, date
                current_year = datetime.now().year
                birth_year = current_year - age
                birth_date = date(birth_year, 1, 1)  # Default to Jan 1
                
                # Map CSV data to model fields
                youth = YouthProfile(
                    first_name=row['first_name'],
                    last_name=row['last_name'],
                    age=age,
                    gender=row['gender'],
                    education=row['education'],
                    occupation=row['occupation'],
                    monthly_income=float(row['monthly_income']),
                    barangay=row['barangay'],
                    skills=row['skills'],
                    interests=row['interests'],
                    street='Unknown',  # Default value
                    registration_status='APPROVED',
                    is_active=True,
                    registered_by=admin_user,
                    birth_date=birth_date,  # Now a proper date object
                    civil_status='SINGLE',
                    contact_number='',
                    email='',
                    father_name='',
                    mother_name='',
                    father_occupation='',
                    mother_occupation='',
                    family_income=0,
                    number_of_siblings=0,
                )
                
                # Save without triggering age calculation in save() method
                youth.save(skip_age_calculation=True)
                imported += 1
                
                if imported % 50 == 0:
                    self.stdout.write(f"Imported {imported} youth profiles...")
                    
            except Exception as e:
                error_msg = f"Row {index + 1} ({row.get('first_name', 'Unknown')}): {str(e)}"
                errors.append(error_msg)
                self.stdout.write(self.style.WARNING(error_msg))
        
        self.stdout.write(self.style.SUCCESS(f"Successfully imported {imported} youth profiles"))
        
        if errors:
            self.stdout.write(self.style.WARNING(f"Total errors: {len(errors)}"))
            # Save errors to file
            error_file = os.path.join(base_dir, 'import_errors.txt')
            with open(error_file, 'w') as f:
                for error in errors[:50]:  # First 50 errors
                    f.write(error + '\n')
            self.stdout.write(f"See {error_file} for details")
            
    except Exception as e:
        self.stdout.write(self.style.ERROR(f"Error reading CSV: {str(e)}"))