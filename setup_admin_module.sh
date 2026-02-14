#!/bin/bash
# Magnus ERP - RBAC Module Complete Setup
# This script will:
# 1. Create migrations
# 2. Apply migrations
# 3. Seed RBAC data (permissions, roles, demo users)

set -e  # Exit on error

echo "========================================="
echo "  Magnus ERP - RBAC Module Setup"
echo "========================================="
echo ""

# Navigate to project directory
cd /home/alexjut/proyectos/antigravity

# Step 1: Create migrations
echo "📦 Step 1/3: Creating migrations..."
python3 manage.py makemigrations admin_module

if [ $? -ne 0 ]; then
    echo "❌ Failed to create migrations"
    exit 1
fi

echo "✅ Migrations created"
echo ""

# Step 2: Apply migrations
echo "🔄 Step 2/3: Applying migrations..."
python3 manage.py migrate

if [ $? -ne 0 ]; then
    echo "❌ Failed to apply migrations"
    exit 1
fi

echo "✅ Migrations applied"
echo ""

# Step 3: Seed RBAC data
echo "🌱 Step 3/3: Seeding RBAC data..."
python3 manage.py seed_rbac

if [ $? -ne 0 ]; then
    echo "❌ Failed to seed RBAC data"
    exit 1
fi

echo ""
echo "========================================="
echo "✅ RBAC Module Setup Complete!"
echo "========================================="
echo ""
echo "📋 What was created:"
echo "  - 4 database tables (Permission, Role, RolePermission, UserRole)"
echo "  - 50+ permissions across all modules"
echo "  - 5 system roles (Admin, Gerencia, Ventas, Inventario, Contabilidad)"
echo "  - 4 demo users with assigned roles"
echo ""
echo "🔑 Demo Users:"
echo "  - admin_demo@magnus.com (Admin) - password: demo123"
echo "  - ventas_demo@magnus.com (Ventas) - password: demo123"
echo "  - inventario_demo@magnus.com (Inventario) - password: demo123"
echo "  - contador_demo@magnus.com (Contabilidad) - password: demo123"
echo ""
echo "📝 Next Steps:"
echo "  1. Continue with backend API implementation"
echo "  2. Test permissions in Django admin: http://localhost:8000/admin/"
echo ""
