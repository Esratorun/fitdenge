"""İlk şema: SRS v1.0'daki tüm varlıklar (M1-M7).

Kısıtlar: beğenide (kullanıcı, gönderi) tekil (FR-19); takipte (takip eden,
takip edilen) tekil ve kendini takip yasak (FR-18); aynı danışan-uzman ve aynı
uzmanlık rolü için tek ACTIVE abonelik (BR-03, SQLite kısmi tekil indeks);
aynı anda tek PENDING uzman başvurusu (BR-07).

Revision ID: 0001
Revises:
Create Date: 2026-12-03 21:33:19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

import fitdenge.core.datetime_type
import fitdenge.core.decimal_type

revision: str = '0001'
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table('foods',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=100), nullable=False),
    sa.Column('kcal_per_100g', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.Column('protein_per_100g', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.Column('carb_per_100g', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.Column('fat_per_100g', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_foods')),
    sa.UniqueConstraint('name', name=op.f('uq_foods_name'))
    )
    op.create_table('met_values',
    sa.Column('workout_type', sa.Enum('WALKING', 'RUNNING', 'CYCLING', 'FITNESS', 'SWIMMING', 'OTHER', name='workout_type', native_enum=False, create_constraint=True), nullable=False),
    sa.Column('label', sa.String(length=50), nullable=False),
    sa.Column('met', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.PrimaryKeyConstraint('workout_type', name=op.f('pk_met_values'))
    )
    op.create_table('users',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('full_name', sa.String(length=100), nullable=False),
    sa.Column('email', sa.String(length=254), nullable=False),
    sa.Column('password_hash', sa.String(length=60), nullable=False),
    sa.Column('role', sa.Enum('USER', 'DIETITIAN', 'COACH', 'ADMIN', name='user_role', native_enum=False, create_constraint=True), nullable=False),
    sa.Column('birth_date', sa.Date(), nullable=True),
    sa.Column('height_cm', sa.Integer(), nullable=True),
    sa.Column('weight_kg', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=True),
    sa.Column('kvkk_consent_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=True),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.CheckConstraint("role = 'ADMIN' OR (birth_date IS NOT NULL AND height_cm IS NOT NULL AND weight_kg IS NOT NULL AND kvkk_consent_at IS NOT NULL)", name=op.f('ck_users_profile_required')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_users')),
    sa.UniqueConstraint('email', name=op.f('uq_users_email'))
    )
    op.create_table('expert_applications',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('status', sa.Enum('PENDING', 'APPROVED', 'REJECTED', name='application_status', native_enum=False, create_constraint=True), nullable=False),
    sa.Column('submitted_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.Column('decided_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=True),
    sa.Column('decided_by_id', sa.Integer(), nullable=True),
    sa.Column('rejection_reason', sa.Text(), nullable=True),
    sa.CheckConstraint("status != 'REJECTED' OR rejection_reason IS NOT NULL", name=op.f('ck_expert_applications_rejection_reason_required')),
    sa.ForeignKeyConstraint(['decided_by_id'], ['users.id'], name=op.f('fk_expert_applications_decided_by_id_users')),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_expert_applications_user_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_expert_applications'))
    )
    with op.batch_alter_table('expert_applications', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_expert_applications_user_id'), ['user_id'], unique=False)
        batch_op.create_index('uq_expert_applications_one_pending', ['user_id'], unique=True, sqlite_where=sa.text("status = 'PENDING'"))

    op.create_table('expert_profiles',
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('specialty', sa.String(length=100), nullable=False),
    sa.Column('bio', sa.Text(), nullable=False),
    sa.Column('monthly_fee', fitdenge.core.decimal_type.DecimalText(scale=2), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_expert_profiles_user_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('user_id', name=op.f('pk_expert_profiles'))
    )
    op.create_table('follows',
    sa.Column('follower_id', sa.Integer(), nullable=False),
    sa.Column('followee_id', sa.Integer(), nullable=False),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.CheckConstraint('follower_id != followee_id', name=op.f('ck_follows_no_self_follow')),
    sa.ForeignKeyConstraint(['followee_id'], ['users.id'], name=op.f('fk_follows_followee_id_users'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['follower_id'], ['users.id'], name=op.f('fk_follows_follower_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('follower_id', 'followee_id', name='pk_follows')
    )
    with op.batch_alter_table('follows', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_follows_followee_id'), ['followee_id'], unique=False)

    op.create_table('meal_items',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('food_id', sa.Integer(), nullable=False),
    sa.Column('meal_type', sa.Enum('BREAKFAST', 'LUNCH', 'DINNER', 'SNACK', name='meal_type', native_enum=False, create_constraint=True), nullable=False),
    sa.Column('entry_date', sa.Date(), nullable=False),
    sa.Column('quantity_g', sa.Integer(), nullable=False),
    sa.Column('kcal', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.Column('protein_g', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.Column('carb_g', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.Column('fat_g', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['food_id'], ['foods.id'], name=op.f('fk_meal_items_food_id_foods')),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_meal_items_user_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_meal_items'))
    )
    with op.batch_alter_table('meal_items', schema=None) as batch_op:
        batch_op.create_index('ix_meal_items_user_date', ['user_id', 'entry_date'], unique=False)

    op.create_table('posts',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('author_id', sa.Integer(), nullable=False),
    sa.Column('body', sa.Text(), nullable=False),
    sa.Column('image_path', sa.String(length=500), nullable=True),
    sa.Column('progress_date', sa.Date(), nullable=True),
    sa.Column('progress_kcal_in', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=True),
    sa.Column('progress_kcal_burned', sa.Integer(), nullable=True),
    sa.Column('progress_water_ml', sa.Integer(), nullable=True),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.CheckConstraint('(progress_date IS NULL AND progress_kcal_in IS NULL AND progress_kcal_burned IS NULL AND progress_water_ml IS NULL) OR (progress_date IS NOT NULL AND progress_kcal_in IS NOT NULL AND progress_kcal_burned IS NOT NULL AND progress_water_ml IS NOT NULL)', name=op.f('ck_posts_progress_card_complete')),
    sa.ForeignKeyConstraint(['author_id'], ['users.id'], name=op.f('fk_posts_author_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_posts'))
    )
    with op.batch_alter_table('posts', schema=None) as batch_op:
        batch_op.create_index('ix_posts_author_created', ['author_id', 'created_at'], unique=False)
        batch_op.create_index('ix_posts_created', ['created_at'], unique=False)

    op.create_table('subscriptions',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('client_id', sa.Integer(), nullable=False),
    sa.Column('expert_id', sa.Integer(), nullable=False),
    sa.Column('expert_role', sa.Enum('USER', 'DIETITIAN', 'COACH', 'ADMIN', name='subscription_expert_role', native_enum=False, create_constraint=True), nullable=False),
    sa.Column('status', sa.Enum('ACTIVE', 'CANCELLED', 'EXPIRED', name='subscription_status', native_enum=False, create_constraint=True), nullable=False),
    sa.Column('monthly_fee', fitdenge.core.decimal_type.DecimalText(scale=2), nullable=False),
    sa.Column('started_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.Column('ends_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.Column('cancelled_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=True),
    sa.Column('refund_amount', fitdenge.core.decimal_type.DecimalText(scale=2), nullable=True),
    sa.CheckConstraint("expert_role IN ('DIETITIAN', 'COACH')", name=op.f('ck_subscriptions_expert_role_is_expert')),
    sa.CheckConstraint("status != 'CANCELLED' OR (cancelled_at IS NOT NULL AND refund_amount IS NOT NULL)", name=op.f('ck_subscriptions_cancel_fields_required')),
    sa.CheckConstraint('client_id != expert_id', name=op.f('ck_subscriptions_client_not_expert')),
    sa.ForeignKeyConstraint(['client_id'], ['users.id'], name=op.f('fk_subscriptions_client_id_users')),
    sa.ForeignKeyConstraint(['expert_id'], ['users.id'], name=op.f('fk_subscriptions_expert_id_users')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_subscriptions'))
    )
    with op.batch_alter_table('subscriptions', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_subscriptions_client_id'), ['client_id'], unique=False)
        batch_op.create_index('ix_subscriptions_expert_status', ['expert_id', 'status'], unique=False)
        batch_op.create_index('uq_subscriptions_active_client_expert', ['client_id', 'expert_id'], unique=True, sqlite_where=sa.text("status = 'ACTIVE'"))
        batch_op.create_index('uq_subscriptions_active_client_role', ['client_id', 'expert_role'], unique=True, sqlite_where=sa.text("status = 'ACTIVE'"))

    op.create_table('user_sessions',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('token_hash', sa.String(length=64), nullable=False),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_user_sessions_user_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_user_sessions')),
    sa.UniqueConstraint('token_hash', name=op.f('uq_user_sessions_token_hash'))
    )
    with op.batch_alter_table('user_sessions', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_user_sessions_user_id'), ['user_id'], unique=False)

    op.create_table('water_logs',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('entry_date', sa.Date(), nullable=False),
    sa.Column('amount_ml', sa.Integer(), nullable=False),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_water_logs_user_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_water_logs'))
    )
    with op.batch_alter_table('water_logs', schema=None) as batch_op:
        batch_op.create_index('ix_water_logs_user_date', ['user_id', 'entry_date'], unique=False)

    op.create_table('water_settings',
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('daily_goal_ml', sa.Integer(), nullable=True),
    sa.Column('glass_size_ml', sa.Integer(), server_default=sa.text('(250)'), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_water_settings_user_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('user_id', name=op.f('pk_water_settings'))
    )
    op.create_table('workouts',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('entry_date', sa.Date(), nullable=False),
    sa.Column('workout_type', sa.Enum('WALKING', 'RUNNING', 'CYCLING', 'FITNESS', 'SWIMMING', 'OTHER', name='workout_type', native_enum=False, create_constraint=True), nullable=False),
    sa.Column('duration_min', sa.Integer(), nullable=False),
    sa.Column('weight_kg_at_entry', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.Column('met_at_entry', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.Column('estimated_kcal', sa.Integer(), nullable=False),
    sa.Column('burned_kcal', sa.Integer(), nullable=False),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_workouts_user_id_users'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['workout_type'], ['met_values.workout_type'], name=op.f('fk_workouts_workout_type_met_values')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_workouts'))
    )
    with op.batch_alter_table('workouts', schema=None) as batch_op:
        batch_op.create_index('ix_workouts_user_date', ['user_id', 'entry_date'], unique=False)

    op.create_table('application_documents',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('application_id', sa.Integer(), nullable=False),
    sa.Column('original_filename', sa.String(length=255), nullable=False),
    sa.Column('stored_path', sa.String(length=500), nullable=False),
    sa.Column('content_type', sa.String(length=50), nullable=False),
    sa.Column('size_bytes', sa.Integer(), nullable=False),
    sa.Column('uploaded_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['application_id'], ['expert_applications.id'], name=op.f('fk_application_documents_application_id_expert_applications'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_application_documents')),
    sa.UniqueConstraint('stored_path', name=op.f('uq_application_documents_stored_path'))
    )
    with op.batch_alter_table('application_documents', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_application_documents_application_id'), ['application_id'], unique=False)

    op.create_table('comments',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('post_id', sa.Integer(), nullable=False),
    sa.Column('author_id', sa.Integer(), nullable=False),
    sa.Column('body', sa.Text(), nullable=False),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['author_id'], ['users.id'], name=op.f('fk_comments_author_id_users'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['post_id'], ['posts.id'], name=op.f('fk_comments_post_id_posts'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_comments'))
    )
    with op.batch_alter_table('comments', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_comments_post_id'), ['post_id'], unique=False)

    op.create_table('likes',
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('post_id', sa.Integer(), nullable=False),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['post_id'], ['posts.id'], name=op.f('fk_likes_post_id_posts'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_likes_user_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('user_id', 'post_id', name='pk_likes')
    )
    with op.batch_alter_table('likes', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_likes_post_id'), ['post_id'], unique=False)

    op.create_table('rooms',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('subscription_id', sa.Integer(), nullable=False),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['subscription_id'], ['subscriptions.id'], name=op.f('fk_rooms_subscription_id_subscriptions'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_rooms')),
    sa.UniqueConstraint('subscription_id', name=op.f('uq_rooms_subscription_id'))
    )
    op.create_table('daily_summary_cards',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('room_id', sa.Integer(), nullable=False),
    sa.Column('sender_id', sa.Integer(), nullable=False),
    sa.Column('summary_date', sa.Date(), nullable=False),
    sa.Column('kcal_in', fitdenge.core.decimal_type.DecimalText(scale=1), nullable=False),
    sa.Column('kcal_burned', sa.Integer(), nullable=False),
    sa.Column('water_ml', sa.Integer(), nullable=False),
    sa.Column('note', sa.Text(), nullable=True),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['room_id'], ['rooms.id'], name=op.f('fk_daily_summary_cards_room_id_rooms'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['sender_id'], ['users.id'], name=op.f('fk_daily_summary_cards_sender_id_users')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_daily_summary_cards'))
    )
    with op.batch_alter_table('daily_summary_cards', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_daily_summary_cards_room_id'), ['room_id'], unique=False)

    op.create_table('programs',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('room_id', sa.Integer(), nullable=False),
    sa.Column('program_type', sa.Enum('DIET', 'EXERCISE', name='program_type', native_enum=False, create_constraint=True), nullable=False),
    sa.Column('start_date', sa.Date(), nullable=False),
    sa.Column('end_date', sa.Date(), nullable=False),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.Column('updated_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=True),
    sa.CheckConstraint('start_date <= end_date', name=op.f('ck_programs_date_range')),
    sa.ForeignKeyConstraint(['room_id'], ['rooms.id'], name=op.f('fk_programs_room_id_rooms'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_programs')),
    sa.UniqueConstraint('room_id', name=op.f('uq_programs_room_id'))
    )
    op.create_table('messages',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('room_id', sa.Integer(), nullable=False),
    sa.Column('sender_id', sa.Integer(), nullable=False),
    sa.Column('body', sa.Text(), nullable=False),
    sa.Column('reply_to_card_id', sa.Integer(), nullable=True),
    sa.Column('created_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['reply_to_card_id'], ['daily_summary_cards.id'], name=op.f('fk_messages_reply_to_card_id_daily_summary_cards'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['room_id'], ['rooms.id'], name=op.f('fk_messages_room_id_rooms'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['sender_id'], ['users.id'], name=op.f('fk_messages_sender_id_users')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_messages'))
    )
    with op.batch_alter_table('messages', schema=None) as batch_op:
        batch_op.create_index('ix_messages_room_created', ['room_id', 'created_at'], unique=False)

    op.create_table('program_items',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('program_id', sa.Integer(), nullable=False),
    sa.Column('item_date', sa.Date(), nullable=False),
    sa.Column('description', sa.Text(), nullable=False),
    sa.Column('status', sa.Enum('PENDING', 'COMPLETED', 'SKIPPED', name='program_item_status', native_enum=False, create_constraint=True), nullable=False),
    sa.Column('status_updated_at', fitdenge.core.datetime_type.UTCDateTime(), nullable=True),
    sa.ForeignKeyConstraint(['program_id'], ['programs.id'], name=op.f('fk_program_items_program_id_programs'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_program_items'))
    )
    with op.batch_alter_table('program_items', schema=None) as batch_op:
        batch_op.create_index('ix_program_items_program_date', ['program_id', 'item_date'], unique=False)



def downgrade() -> None:
    with op.batch_alter_table('program_items', schema=None) as batch_op:
        batch_op.drop_index('ix_program_items_program_date')

    op.drop_table('program_items')
    with op.batch_alter_table('messages', schema=None) as batch_op:
        batch_op.drop_index('ix_messages_room_created')

    op.drop_table('messages')
    op.drop_table('programs')
    with op.batch_alter_table('daily_summary_cards', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_daily_summary_cards_room_id'))

    op.drop_table('daily_summary_cards')
    op.drop_table('rooms')
    with op.batch_alter_table('likes', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_likes_post_id'))

    op.drop_table('likes')
    with op.batch_alter_table('comments', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_comments_post_id'))

    op.drop_table('comments')
    with op.batch_alter_table('application_documents', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_application_documents_application_id'))

    op.drop_table('application_documents')
    with op.batch_alter_table('workouts', schema=None) as batch_op:
        batch_op.drop_index('ix_workouts_user_date')

    op.drop_table('workouts')
    op.drop_table('water_settings')
    with op.batch_alter_table('water_logs', schema=None) as batch_op:
        batch_op.drop_index('ix_water_logs_user_date')

    op.drop_table('water_logs')
    with op.batch_alter_table('user_sessions', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_user_sessions_user_id'))

    op.drop_table('user_sessions')
    with op.batch_alter_table('subscriptions', schema=None) as batch_op:
        batch_op.drop_index('uq_subscriptions_active_client_role', sqlite_where=sa.text("status = 'ACTIVE'"))
        batch_op.drop_index('uq_subscriptions_active_client_expert', sqlite_where=sa.text("status = 'ACTIVE'"))
        batch_op.drop_index('ix_subscriptions_expert_status')
        batch_op.drop_index(batch_op.f('ix_subscriptions_client_id'))

    op.drop_table('subscriptions')
    with op.batch_alter_table('posts', schema=None) as batch_op:
        batch_op.drop_index('ix_posts_created')
        batch_op.drop_index('ix_posts_author_created')

    op.drop_table('posts')
    with op.batch_alter_table('meal_items', schema=None) as batch_op:
        batch_op.drop_index('ix_meal_items_user_date')

    op.drop_table('meal_items')
    with op.batch_alter_table('follows', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_follows_followee_id'))

    op.drop_table('follows')
    op.drop_table('expert_profiles')
    with op.batch_alter_table('expert_applications', schema=None) as batch_op:
        batch_op.drop_index('uq_expert_applications_one_pending', sqlite_where=sa.text("status = 'PENDING'"))
        batch_op.drop_index(batch_op.f('ix_expert_applications_user_id'))

    op.drop_table('expert_applications')
    op.drop_table('users')
    op.drop_table('met_values')
    op.drop_table('foods')
