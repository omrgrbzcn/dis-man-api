/* ============================================================
   dismanagerDB - Afet yönetimi uygulaması veritabanı
   SQL Server Express için. SSMS'te açıp tamamını çalıştırın (F5).
   Veritabanı yoksa oluşturur; tablolar varsa önce siler.
   ============================================================ */
USE [master]
GO
IF DB_ID(N'dismanagerDB') IS NULL CREATE DATABASE [dismanagerDB]
GO
USE [dismanagerDB]
GO
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO

/* ---------- Eski tabloları sil (önce yabancı anahtarlar) ---------- */
DECLARE @sql NVARCHAR(MAX) = N'';
SELECT @sql += N'ALTER TABLE ' + QUOTENAME(OBJECT_SCHEMA_NAME(parent_object_id)) + N'.' + QUOTENAME(OBJECT_NAME(parent_object_id)) + N' DROP CONSTRAINT ' + QUOTENAME(name) + N';'
FROM sys.foreign_keys;
EXEC sp_executesql @sql;
GO
DROP TABLE IF EXISTS [dbo].[USER_SESSIONS]
DROP TABLE IF EXISTS [dbo].[USER_PREP]
DROP TABLE IF EXISTS [dbo].[USER_BAG_ITEMS]
DROP TABLE IF EXISTS [dbo].[TRIAGE_RESULTS]
DROP TABLE IF EXISTS [dbo].[FLOOD_REPORTS]
DROP TABLE IF EXISTS [dbo].[HAZARDS]
DROP TABLE IF EXISTS [dbo].[NEED_REQUESTS]
DROP TABLE IF EXISTS [dbo].[QUICK_REPORTS]
DROP TABLE IF EXISTS [dbo].[CALL_DISMISSALS]
DROP TABLE IF EXISTS [dbo].[HELP_CALLS]
DROP TABLE IF EXISTS [dbo].[VOLUNTEER_EQUIPMENT]
DROP TABLE IF EXISTS [dbo].[VOLUNTEER_SKILLS]
DROP TABLE IF EXISTS [dbo].[VOLUNTEERS]
DROP TABLE IF EXISTS [dbo].[PHONE_VERIFICATIONS]
DROP TABLE IF EXISTS [dbo].[FAMILY_ILLNESSES]
DROP TABLE IF EXISTS [dbo].[FAMILY]
DROP TABLE IF EXISTS [dbo].[PETS]
DROP TABLE IF EXISTS [dbo].[USER_MEDICINES]
DROP TABLE IF EXISTS [dbo].[USER_ILLNESSES]
DROP TABLE IF EXISTS [dbo].[USER_LOCATIONS]
DROP TABLE IF EXISTS [dbo].[RECOVERY_ADDRESSES]
DROP TABLE IF EXISTS [dbo].[USERS]
DROP TABLE IF EXISTS [dbo].[REPORT_TYPES]
DROP TABLE IF EXISTS [dbo].[NEED_STATUSES]
DROP TABLE IF EXISTS [dbo].[HAZARD_TYPES]
DROP TABLE IF EXISTS [dbo].[EQUIPMENT]
DROP TABLE IF EXISTS [dbo].[USER_SKILLS]
DROP TABLE IF EXISTS [dbo].[REC_ADDRESS_TYPES]
DROP TABLE IF EXISTS [dbo].[MEDICINES]
DROP TABLE IF EXISTS [dbo].[ILLNESSES]
DROP TABLE IF EXISTS [dbo].[FAMILY_PLANS]
DROP TABLE IF EXISTS [dbo].[FAMILY_STATUSES]
DROP TABLE IF EXISTS [dbo].[AGE_GROUPS]
DROP TABLE IF EXISTS [dbo].[DISASTERS]
DROP TABLE IF EXISTS [dbo].[USER_TYPES]
DROP TABLE IF EXISTS [dbo].[PROFILES]
GO

/* ---------- Tablolar ---------- */
CREATE TABLE [dbo].[USER_TYPES](
	[user_typesID] [int] IDENTITY(1,1) NOT NULL,
	[user_type] [varchar](50) NULL,
	CONSTRAINT [PK_USER_TYPES] PRIMARY KEY CLUSTERED ([user_typesID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[DISASTERS](
	[disasterID] [int] IDENTITY(1,1) NOT NULL,
	[disaster_code] [varchar](20) NOT NULL,
	[disaster_name] [nvarchar](50) NULL,
	[disaster_desc] [nvarchar](100) NULL,
	CONSTRAINT [PK_DISASTERS] PRIMARY KEY CLUSTERED ([disasterID] ASC),
	CONSTRAINT [UQ_DISASTERS_disaster_code] UNIQUE ([disaster_code])
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[AGE_GROUPS](
	[age_groupID] [int] IDENTITY(1,1) NOT NULL,
	[age_group_code] [varchar](20) NOT NULL,
	[age_group_name] [nvarchar](50) NOT NULL,
	CONSTRAINT [PK_AGE_GROUPS] PRIMARY KEY CLUSTERED ([age_groupID] ASC),
	CONSTRAINT [UQ_AGE_GROUPS_age_group_code] UNIQUE ([age_group_code])
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[FAMILY_STATUSES](
	[statusID] [int] IDENTITY(1,1) NOT NULL,
	[status_code] [varchar](20) NOT NULL,
	[status_name] [nvarchar](50) NOT NULL,
	CONSTRAINT [PK_FAMILY_STATUSES] PRIMARY KEY CLUSTERED ([statusID] ASC),
	CONSTRAINT [UQ_FAMILY_STATUSES_status_code] UNIQUE ([status_code])
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[FAMILY_PLANS](
	[planID] [int] IDENTITY(1,1) NOT NULL,
	[plan_code] [varchar](30) NOT NULL,
	[plan_name] [nvarchar](50) NOT NULL,
	CONSTRAINT [PK_FAMILY_PLANS] PRIMARY KEY CLUSTERED ([planID] ASC),
	CONSTRAINT [UQ_FAMILY_PLANS_plan_code] UNIQUE ([plan_code])
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[ILLNESSES](
	[illnessID] [int] IDENTITY(1,1) NOT NULL,
	[illnes_desc] [nvarchar](50) NULL,
	CONSTRAINT [PK_ILLNESSES] PRIMARY KEY CLUSTERED ([illnessID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[MEDICINES](
	[medID] [int] IDENTITY(1,1) NOT NULL,
	[med_desc] [nvarchar](50) NULL,
	CONSTRAINT [PK_MEDICINES] PRIMARY KEY CLUSTERED ([medID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[REC_ADDRESS_TYPES](
	[rec_address_typeID] [int] IDENTITY(1,1) NOT NULL,
	[rec_address_type_name] [nvarchar](50) NOT NULL,
	CONSTRAINT [PK_REC_ADDRESS_TYPES] PRIMARY KEY CLUSTERED ([rec_address_typeID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[USER_SKILLS](
	[skillID] [int] IDENTITY(1,1) NOT NULL,
	[skill_name] [nvarchar](50) NULL,
	[skill_desc] [nvarchar](100) NULL,
	[needs_cert] [bit] NOT NULL CONSTRAINT [DF_USER_SKILLS_needs_cert] DEFAULT ((0)),
	CONSTRAINT [PK_USER_SKILLS] PRIMARY KEY CLUSTERED ([skillID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[EQUIPMENT](
	[equipmentID] [int] IDENTITY(1,1) NOT NULL,
	[equipment_name] [nvarchar](50) NOT NULL,
	CONSTRAINT [PK_EQUIPMENT] PRIMARY KEY CLUSTERED ([equipmentID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[HAZARD_TYPES](
	[hazard_typeID] [int] IDENTITY(1,1) NOT NULL,
	[hazard_code] [varchar](30) NOT NULL,
	[hazard_name] [nvarchar](50) NOT NULL,
	CONSTRAINT [PK_HAZARD_TYPES] PRIMARY KEY CLUSTERED ([hazard_typeID] ASC),
	CONSTRAINT [UQ_HAZARD_TYPES_hazard_code] UNIQUE ([hazard_code])
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[NEED_STATUSES](
	[need_statusID] [int] IDENTITY(1,1) NOT NULL,
	[status_code] [varchar](20) NOT NULL,
	[status_name] [nvarchar](50) NOT NULL,
	CONSTRAINT [PK_NEED_STATUSES] PRIMARY KEY CLUSTERED ([need_statusID] ASC),
	CONSTRAINT [UQ_NEED_STATUSES_status_code] UNIQUE ([status_code])
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[REPORT_TYPES](
	[report_typeID] [int] IDENTITY(1,1) NOT NULL,
	[disasterID] [int] NOT NULL,
	[report_code] [varchar](30) NOT NULL,
	[report_title] [nvarchar](50) NOT NULL,
	[report_subtitle] [nvarchar](100) NULL,
	[is_urgent] [bit] NOT NULL CONSTRAINT [DF_REPORT_TYPES_is_urgent] DEFAULT ((0)),
	[is_safe] [bit] NOT NULL CONSTRAINT [DF_REPORT_TYPES_is_safe] DEFAULT ((0)),
	CONSTRAINT [PK_REPORT_TYPES] PRIMARY KEY CLUSTERED ([report_typeID] ASC),
	CONSTRAINT [UQ_REPORT_TYPES_disasterID_report_code] UNIQUE ([disasterID], [report_code])
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[USERS](
	[userID] [int] IDENTITY(1,1) NOT NULL,
	[user_typesID] [int] NOT NULL CONSTRAINT [DF_USERS_user_typesID] DEFAULT ((1)),
	[username] [nvarchar](50) NOT NULL,
	[phone] [nvarchar](20) NOT NULL,
	[passwordHash] [char](60) NOT NULL,
	[mail] [nvarchar](100) NULL,
	[is_active] [bit] NOT NULL CONSTRAINT [DF_USERS_is_active] DEFAULT ((1)),
	[create_date] [datetime2] NULL CONSTRAINT [DF_USERS_create_date] DEFAULT (sysdatetime()),
	[update_date] [datetime2] NULL,
	CONSTRAINT [PK_USERS] PRIMARY KEY CLUSTERED ([userID] ASC),
	CONSTRAINT [UQ_USERS_phone] UNIQUE ([phone])
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[RECOVERY_ADDRESSES](
	[rec_addressID] [int] IDENTITY(1,1) NOT NULL,
	[rec_address_typeID] [int] NOT NULL,
	[userID] [int] NOT NULL,
	[rec_address_name] [nvarchar](50) NULL,
	[city] [nvarchar](50) NULL,
	[district] [nvarchar](50) NULL,
	[quarter] [nvarchar](50) NULL,
	[street] [nvarchar](50) NULL,
	[building] [nvarchar](50) NULL,
	[floor] [nvarchar](50) NULL,
	[door_number] [nvarchar](50) NULL,
	[address_decs] [nvarchar](250) NULL,
	[update_date] [datetime2] NULL CONSTRAINT [DF_RECOVERY_ADDRESSES_update_date] DEFAULT (sysdatetime()),
	CONSTRAINT [PK_RECOVERY_ADDRESSES] PRIMARY KEY CLUSTERED ([rec_addressID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[USER_LOCATIONS](
	[locationID] [int] IDENTITY(1,1) NOT NULL,
	[userID] [int] NOT NULL,
	[latitude] [decimal](9,6) NOT NULL,
	[longitude] [decimal](9,6) NOT NULL,
	[accuracy_m] [int] NULL,
	[recorded_at] [datetime2] NOT NULL CONSTRAINT [DF_USER_LOCATIONS_recorded_at] DEFAULT (sysdatetime()),
	CONSTRAINT [PK_USER_LOCATIONS] PRIMARY KEY CLUSTERED ([locationID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[USER_ILLNESSES](
	[userID] [int] NOT NULL,
	[illnessID] [int] NOT NULL,
	CONSTRAINT [PK_USER_ILLNESSES] PRIMARY KEY CLUSTERED ([userID] ASC, [illnessID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[USER_MEDICINES](
	[user_medID] [int] IDENTITY(1,1) NOT NULL,
	[userID] [int] NOT NULL,
	[medID] [int] NOT NULL,
	[dose] [nvarchar](100) NULL,
	[create_date] [datetime2] NULL CONSTRAINT [DF_USER_MEDICINES_create_date] DEFAULT (sysdatetime()),
	CONSTRAINT [PK_USER_MEDICINES] PRIMARY KEY CLUSTERED ([user_medID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[PETS](
	[petID] [int] IDENTITY(1,1) NOT NULL,
	[userID] [int] NOT NULL,
	[pet_name] [nvarchar](50) NULL,
	[pet_kind] [nvarchar](50) NULL,
	[pet_note] [nvarchar](100) NULL,
	CONSTRAINT [PK_PETS] PRIMARY KEY CLUSTERED ([petID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[FAMILY](
	[familyID] [int] IDENTITY(1,1) NOT NULL,
	[userID] [int] NOT NULL,
	[family_name] [nvarchar](50) NOT NULL,
	[relation] [nvarchar](50) NULL,
	[family_phone] [nvarchar](20) NULL,
	[family_have_phone] [bit] NOT NULL CONSTRAINT [DF_FAMILY_family_have_phone] DEFAULT ((1)),
	[is_verified] [bit] NOT NULL CONSTRAINT [DF_FAMILY_is_verified] DEFAULT ((0)),
	[linked_userID] [int] NULL,
	[age_groupID] [int] NOT NULL CONSTRAINT [DF_FAMILY_age_groupID] DEFAULT ((1)),
	[lives_with_me] [bit] NOT NULL CONSTRAINT [DF_FAMILY_lives_with_me] DEFAULT ((1)),
	[statusID] [int] NOT NULL CONSTRAINT [DF_FAMILY_statusID] DEFAULT ((1)),
	[planID] [int] NOT NULL CONSTRAINT [DF_FAMILY_planID] DEFAULT ((1)),
	[status_note] [nvarchar](250) NULL,
	[status_updated_by] [nvarchar](100) NULL,
	[status_updated_at] [datetime2] NULL,
	[create_date] [datetime2] NULL CONSTRAINT [DF_FAMILY_create_date] DEFAULT (sysdatetime()),
	CONSTRAINT [PK_FAMILY] PRIMARY KEY CLUSTERED ([familyID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[FAMILY_ILLNESSES](
	[familyID] [int] NOT NULL,
	[illnessID] [int] NOT NULL,
	CONSTRAINT [PK_FAMILY_ILLNESSES] PRIMARY KEY CLUSTERED ([familyID] ASC, [illnessID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[PHONE_VERIFICATIONS](
	[verificationID] [int] IDENTITY(1,1) NOT NULL,
	[userID] [int] NOT NULL,
	[phone] [nvarchar](20) NOT NULL,
	[code_hash] [char](60) NOT NULL,
	[expires_at] [datetime2] NOT NULL,
	[is_used] [bit] NOT NULL CONSTRAINT [DF_PHONE_VERIFICATIONS_is_used] DEFAULT ((0)),
	[create_date] [datetime2] NULL CONSTRAINT [DF_PHONE_VERIFICATIONS_create_date] DEFAULT (sysdatetime()),
	CONSTRAINT [PK_PHONE_VERIFICATIONS] PRIMARY KEY CLUSTERED ([verificationID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[VOLUNTEERS](
	[userID] [int] NOT NULL,
	[is_active] [bit] NOT NULL CONSTRAINT [DF_VOLUNTEERS_is_active] DEFAULT ((1)),
	[is_available] [bit] NOT NULL CONSTRAINT [DF_VOLUNTEERS_is_available] DEFAULT ((1)),
	[night_ok] [bit] NOT NULL CONSTRAINT [DF_VOLUNTEERS_night_ok] DEFAULT ((0)),
	[radius_km] [int] NOT NULL CONSTRAINT [DF_VOLUNTEERS_radius_km] DEFAULT ((2)),
	[helped_count] [int] NOT NULL CONSTRAINT [DF_VOLUNTEERS_helped_count] DEFAULT ((0)),
	[join_date] [datetime2] NULL CONSTRAINT [DF_VOLUNTEERS_join_date] DEFAULT (sysdatetime()),
	CONSTRAINT [PK_VOLUNTEERS] PRIMARY KEY CLUSTERED ([userID] ASC),
	CONSTRAINT [CK_VOLUNTEERS_1] CHECK ([radius_km] BETWEEN 1 AND 10)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[VOLUNTEER_SKILLS](
	[userID] [int] NOT NULL,
	[skillID] [int] NOT NULL,
	[cert_status] [varchar](20) NOT NULL CONSTRAINT [DF_VOLUNTEER_SKILLS_cert_status] DEFAULT ('none'),
	[cert_file] [nvarchar](255) NULL,
	[cert_updated_at] [datetime2] NULL,
	CONSTRAINT [PK_VOLUNTEER_SKILLS] PRIMARY KEY CLUSTERED ([userID] ASC, [skillID] ASC),
	CONSTRAINT [CK_VOLUNTEER_SKILLS_1] CHECK ([cert_status] IN ('none','pending','verified'))
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[VOLUNTEER_EQUIPMENT](
	[userID] [int] NOT NULL,
	[equipmentID] [int] NOT NULL,
	CONSTRAINT [PK_VOLUNTEER_EQUIPMENT] PRIMARY KEY CLUSTERED ([userID] ASC, [equipmentID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[HELP_CALLS](
	[callID] [int] IDENTITY(1,1) NOT NULL,
	[requester_userID] [int] NULL,
	[title] [nvarchar](100) NOT NULL,
	[call_desc] [nvarchar](250) NULL,
	[skillID] [int] NULL,
	[latitude] [decimal](9,6) NOT NULL,
	[longitude] [decimal](9,6) NOT NULL,
	[call_status] [varchar](20) NOT NULL CONSTRAINT [DF_HELP_CALLS_call_status] DEFAULT ('open'),
	[accepted_userID] [int] NULL,
	[create_date] [datetime2] NULL CONSTRAINT [DF_HELP_CALLS_create_date] DEFAULT (sysdatetime()),
	[accepted_at] [datetime2] NULL,
	[completed_at] [datetime2] NULL,
	CONSTRAINT [PK_HELP_CALLS] PRIMARY KEY CLUSTERED ([callID] ASC),
	CONSTRAINT [CK_HELP_CALLS_1] CHECK ([call_status] IN ('open','accepted','completed','cancelled'))
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[CALL_DISMISSALS](
	[userID] [int] NOT NULL,
	[callID] [int] NOT NULL,
	CONSTRAINT [PK_CALL_DISMISSALS] PRIMARY KEY CLUSTERED ([userID] ASC, [callID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[QUICK_REPORTS](
	[reportID] [int] IDENTITY(1,1) NOT NULL,
	[userID] [int] NOT NULL,
	[report_typeID] [int] NOT NULL,
	[latitude] [decimal](9,6) NULL,
	[longitude] [decimal](9,6) NULL,
	[is_cancelled] [bit] NOT NULL CONSTRAINT [DF_QUICK_REPORTS_is_cancelled] DEFAULT ((0)),
	[create_date] [datetime2] NULL CONSTRAINT [DF_QUICK_REPORTS_create_date] DEFAULT (sysdatetime()),
	CONSTRAINT [PK_QUICK_REPORTS] PRIMARY KEY CLUSTERED ([reportID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[NEED_REQUESTS](
	[needID] [int] IDENTITY(1,1) NOT NULL,
	[userID] [int] NOT NULL,
	[item_name] [nvarchar](50) NOT NULL,
	[quantity] [int] NOT NULL CONSTRAINT [DF_NEED_REQUESTS_quantity] DEFAULT ((1)),
	[note] [nvarchar](250) NULL,
	[need_statusID] [int] NOT NULL CONSTRAINT [DF_NEED_REQUESTS_need_statusID] DEFAULT ((1)),
	[latitude] [decimal](9,6) NULL,
	[longitude] [decimal](9,6) NULL,
	[create_date] [datetime2] NULL CONSTRAINT [DF_NEED_REQUESTS_create_date] DEFAULT (sysdatetime()),
	[update_date] [datetime2] NULL,
	CONSTRAINT [PK_NEED_REQUESTS] PRIMARY KEY CLUSTERED ([needID] ASC),
	CONSTRAINT [CK_NEED_REQUESTS_1] CHECK ([quantity] > 0)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[HAZARDS](
	[hazardID] [int] IDENTITY(1,1) NOT NULL,
	[userID] [int] NULL,
	[hazard_typeID] [int] NOT NULL,
	[latitude] [decimal](9,6) NOT NULL,
	[longitude] [decimal](9,6) NOT NULL,
	[confirmations] [int] NOT NULL CONSTRAINT [DF_HAZARDS_confirmations] DEFAULT ((1)),
	[is_active] [bit] NOT NULL CONSTRAINT [DF_HAZARDS_is_active] DEFAULT ((1)),
	[create_date] [datetime2] NULL CONSTRAINT [DF_HAZARDS_create_date] DEFAULT (sysdatetime()),
	[resolved_at] [datetime2] NULL,
	CONSTRAINT [PK_HAZARDS] PRIMARY KEY CLUSTERED ([hazardID] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[FLOOD_REPORTS](
	[flood_reportID] [int] IDENTITY(1,1) NOT NULL,
	[userID] [int] NOT NULL,
	[water_level] [varchar](20) NOT NULL,
	[is_rising] [bit] NOT NULL CONSTRAINT [DF_FLOOD_REPORTS_is_rising] DEFAULT ((0)),
	[note] [nvarchar](250) NULL,
	[latitude] [decimal](9,6) NULL,
	[longitude] [decimal](9,6) NULL,
	[create_date] [datetime2] NULL CONSTRAINT [DF_FLOOD_REPORTS_create_date] DEFAULT (sysdatetime()),
	CONSTRAINT [PK_FLOOD_REPORTS] PRIMARY KEY CLUSTERED ([flood_reportID] ASC),
	CONSTRAINT [CK_FLOOD_REPORTS_1] CHECK ([water_level] IN ('ankle','knee','waist','impassable'))
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[TRIAGE_RESULTS](
	[triageID] [int] IDENTITY(1,1) NOT NULL,
	[userID] [int] NOT NULL,
	[triage_level] [varchar](20) NOT NULL,
	[note] [nvarchar](500) NULL,
	[latitude] [decimal](9,6) NULL,
	[longitude] [decimal](9,6) NULL,
	[create_date] [datetime2] NULL CONSTRAINT [DF_TRIAGE_RESULTS_create_date] DEFAULT (sysdatetime()),
	CONSTRAINT [PK_TRIAGE_RESULTS] PRIMARY KEY CLUSTERED ([triageID] ASC),
	CONSTRAINT [CK_TRIAGE_RESULTS_1] CHECK ([triage_level] IN ('red','yellow','green','critical'))
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[USER_BAG_ITEMS](
	[userID] [int] NOT NULL,
	[item_code] [varchar](50) NOT NULL,
	[is_packed] [bit] NOT NULL CONSTRAINT [DF_USER_BAG_ITEMS_is_packed] DEFAULT ((0)),
	[expiry_date] [date] NULL,
	[update_date] [datetime2] NULL CONSTRAINT [DF_USER_BAG_ITEMS_update_date] DEFAULT (sysdatetime()),
	CONSTRAINT [PK_USER_BAG_ITEMS] PRIMARY KEY CLUSTERED ([userID] ASC, [item_code] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[USER_PREP](
	[userID] [int] NOT NULL,
	[prep_code] [varchar](30) NOT NULL,
	[completed_at] [datetime2] NULL CONSTRAINT [DF_USER_PREP_completed_at] DEFAULT (sysdatetime()),
	CONSTRAINT [PK_USER_PREP] PRIMARY KEY CLUSTERED ([userID] ASC, [prep_code] ASC)
) ON [PRIMARY]
GO
CREATE TABLE [dbo].[USER_SESSIONS](
	[sessionID] [int] IDENTITY(1,1) NOT NULL,
	[userID] [int] NOT NULL,
	[token_hash] [char](64) NOT NULL,
	[create_date] [datetime2] NULL CONSTRAINT [DF_USER_SESSIONS_create_date] DEFAULT (sysdatetime()),
	[last_used] [datetime2] NULL,
	CONSTRAINT [PK_USER_SESSIONS] PRIMARY KEY CLUSTERED ([sessionID] ASC),
	CONSTRAINT [UQ_USER_SESSIONS_token_hash] UNIQUE ([token_hash])
) ON [PRIMARY]
GO

/* ---------- Yabancı anahtarlar ---------- */
ALTER TABLE [dbo].[REPORT_TYPES] WITH CHECK ADD CONSTRAINT [FK_REPORT_TYPES_DISASTERS_disasterID] FOREIGN KEY([disasterID]) REFERENCES [dbo].[DISASTERS] ([disasterID])
ALTER TABLE [dbo].[USERS] WITH CHECK ADD CONSTRAINT [FK_USERS_USER_TYPES_user_typesID] FOREIGN KEY([user_typesID]) REFERENCES [dbo].[USER_TYPES] ([user_typesID])
ALTER TABLE [dbo].[RECOVERY_ADDRESSES] WITH CHECK ADD CONSTRAINT [FK_RECOVERY_ADDRESSES_REC_ADDRESS_TYPES_rec_address_typeID] FOREIGN KEY([rec_address_typeID]) REFERENCES [dbo].[REC_ADDRESS_TYPES] ([rec_address_typeID])
ALTER TABLE [dbo].[RECOVERY_ADDRESSES] WITH CHECK ADD CONSTRAINT [FK_RECOVERY_ADDRESSES_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[USER_LOCATIONS] WITH CHECK ADD CONSTRAINT [FK_USER_LOCATIONS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[USER_ILLNESSES] WITH CHECK ADD CONSTRAINT [FK_USER_ILLNESSES_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[USER_ILLNESSES] WITH CHECK ADD CONSTRAINT [FK_USER_ILLNESSES_ILLNESSES_illnessID] FOREIGN KEY([illnessID]) REFERENCES [dbo].[ILLNESSES] ([illnessID])
ALTER TABLE [dbo].[USER_MEDICINES] WITH CHECK ADD CONSTRAINT [FK_USER_MEDICINES_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[USER_MEDICINES] WITH CHECK ADD CONSTRAINT [FK_USER_MEDICINES_MEDICINES_medID] FOREIGN KEY([medID]) REFERENCES [dbo].[MEDICINES] ([medID])
ALTER TABLE [dbo].[PETS] WITH CHECK ADD CONSTRAINT [FK_PETS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[FAMILY] WITH CHECK ADD CONSTRAINT [FK_FAMILY_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[FAMILY] WITH CHECK ADD CONSTRAINT [FK_FAMILY_USERS_linked_userID] FOREIGN KEY([linked_userID]) REFERENCES [dbo].[USERS] ([userID])
ALTER TABLE [dbo].[FAMILY] WITH CHECK ADD CONSTRAINT [FK_FAMILY_AGE_GROUPS_age_groupID] FOREIGN KEY([age_groupID]) REFERENCES [dbo].[AGE_GROUPS] ([age_groupID])
ALTER TABLE [dbo].[FAMILY] WITH CHECK ADD CONSTRAINT [FK_FAMILY_FAMILY_STATUSES_statusID] FOREIGN KEY([statusID]) REFERENCES [dbo].[FAMILY_STATUSES] ([statusID])
ALTER TABLE [dbo].[FAMILY] WITH CHECK ADD CONSTRAINT [FK_FAMILY_FAMILY_PLANS_planID] FOREIGN KEY([planID]) REFERENCES [dbo].[FAMILY_PLANS] ([planID])
ALTER TABLE [dbo].[FAMILY_ILLNESSES] WITH CHECK ADD CONSTRAINT [FK_FAMILY_ILLNESSES_FAMILY_familyID] FOREIGN KEY([familyID]) REFERENCES [dbo].[FAMILY] ([familyID]) ON DELETE CASCADE
ALTER TABLE [dbo].[FAMILY_ILLNESSES] WITH CHECK ADD CONSTRAINT [FK_FAMILY_ILLNESSES_ILLNESSES_illnessID] FOREIGN KEY([illnessID]) REFERENCES [dbo].[ILLNESSES] ([illnessID])
ALTER TABLE [dbo].[PHONE_VERIFICATIONS] WITH CHECK ADD CONSTRAINT [FK_PHONE_VERIFICATIONS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[VOLUNTEERS] WITH CHECK ADD CONSTRAINT [FK_VOLUNTEERS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[VOLUNTEER_SKILLS] WITH CHECK ADD CONSTRAINT [FK_VOLUNTEER_SKILLS_VOLUNTEERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[VOLUNTEERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[VOLUNTEER_SKILLS] WITH CHECK ADD CONSTRAINT [FK_VOLUNTEER_SKILLS_USER_SKILLS_skillID] FOREIGN KEY([skillID]) REFERENCES [dbo].[USER_SKILLS] ([skillID])
ALTER TABLE [dbo].[VOLUNTEER_EQUIPMENT] WITH CHECK ADD CONSTRAINT [FK_VOLUNTEER_EQUIPMENT_VOLUNTEERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[VOLUNTEERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[VOLUNTEER_EQUIPMENT] WITH CHECK ADD CONSTRAINT [FK_VOLUNTEER_EQUIPMENT_EQUIPMENT_equipmentID] FOREIGN KEY([equipmentID]) REFERENCES [dbo].[EQUIPMENT] ([equipmentID])
ALTER TABLE [dbo].[HELP_CALLS] WITH CHECK ADD CONSTRAINT [FK_HELP_CALLS_USERS_requester_userID] FOREIGN KEY([requester_userID]) REFERENCES [dbo].[USERS] ([userID])
ALTER TABLE [dbo].[HELP_CALLS] WITH CHECK ADD CONSTRAINT [FK_HELP_CALLS_USERS_accepted_userID] FOREIGN KEY([accepted_userID]) REFERENCES [dbo].[USERS] ([userID])
ALTER TABLE [dbo].[HELP_CALLS] WITH CHECK ADD CONSTRAINT [FK_HELP_CALLS_USER_SKILLS_skillID] FOREIGN KEY([skillID]) REFERENCES [dbo].[USER_SKILLS] ([skillID])
ALTER TABLE [dbo].[CALL_DISMISSALS] WITH CHECK ADD CONSTRAINT [FK_CALL_DISMISSALS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[CALL_DISMISSALS] WITH CHECK ADD CONSTRAINT [FK_CALL_DISMISSALS_HELP_CALLS_callID] FOREIGN KEY([callID]) REFERENCES [dbo].[HELP_CALLS] ([callID]) ON DELETE CASCADE
ALTER TABLE [dbo].[QUICK_REPORTS] WITH CHECK ADD CONSTRAINT [FK_QUICK_REPORTS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[QUICK_REPORTS] WITH CHECK ADD CONSTRAINT [FK_QUICK_REPORTS_REPORT_TYPES_report_typeID] FOREIGN KEY([report_typeID]) REFERENCES [dbo].[REPORT_TYPES] ([report_typeID])
ALTER TABLE [dbo].[NEED_REQUESTS] WITH CHECK ADD CONSTRAINT [FK_NEED_REQUESTS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[NEED_REQUESTS] WITH CHECK ADD CONSTRAINT [FK_NEED_REQUESTS_NEED_STATUSES_need_statusID] FOREIGN KEY([need_statusID]) REFERENCES [dbo].[NEED_STATUSES] ([need_statusID])
ALTER TABLE [dbo].[HAZARDS] WITH CHECK ADD CONSTRAINT [FK_HAZARDS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID])
ALTER TABLE [dbo].[HAZARDS] WITH CHECK ADD CONSTRAINT [FK_HAZARDS_HAZARD_TYPES_hazard_typeID] FOREIGN KEY([hazard_typeID]) REFERENCES [dbo].[HAZARD_TYPES] ([hazard_typeID])
ALTER TABLE [dbo].[FLOOD_REPORTS] WITH CHECK ADD CONSTRAINT [FK_FLOOD_REPORTS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[TRIAGE_RESULTS] WITH CHECK ADD CONSTRAINT [FK_TRIAGE_RESULTS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[USER_BAG_ITEMS] WITH CHECK ADD CONSTRAINT [FK_USER_BAG_ITEMS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[USER_PREP] WITH CHECK ADD CONSTRAINT [FK_USER_PREP_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
ALTER TABLE [dbo].[USER_SESSIONS] WITH CHECK ADD CONSTRAINT [FK_USER_SESSIONS_USERS_userID] FOREIGN KEY([userID]) REFERENCES [dbo].[USERS] ([userID]) ON DELETE CASCADE
GO

/* ---------- Başlangıç verileri ---------- */
SET IDENTITY_INSERT [dbo].[USER_TYPES] ON
INSERT [dbo].[USER_TYPES] ([user_typesID], [user_type]) VALUES (1, N'user')
INSERT [dbo].[USER_TYPES] ([user_typesID], [user_type]) VALUES (2, N'admin')
INSERT [dbo].[USER_TYPES] ([user_typesID], [user_type]) VALUES (3, N'officer')
SET IDENTITY_INSERT [dbo].[USER_TYPES] OFF
GO
SET IDENTITY_INSERT [dbo].[DISASTERS] ON
INSERT [dbo].[DISASTERS] ([disasterID], [disaster_code], [disaster_name], [disaster_desc]) VALUES (1, N'earthquake', N'Deprem', N'Deprem öncesi, anı ve sonrası')
INSERT [dbo].[DISASTERS] ([disasterID], [disaster_code], [disaster_name], [disaster_desc]) VALUES (2, N'flood', N'Sel', N'Sel ve su baskını')
INSERT [dbo].[DISASTERS] ([disasterID], [disaster_code], [disaster_name], [disaster_desc]) VALUES (3, N'fire', N'Yangın', N'Orman ve bina yangını')
SET IDENTITY_INSERT [dbo].[DISASTERS] OFF
GO
SET IDENTITY_INSERT [dbo].[AGE_GROUPS] ON
INSERT [dbo].[AGE_GROUPS] ([age_groupID], [age_group_code], [age_group_name]) VALUES (1, N'adult', N'Yetişkin')
INSERT [dbo].[AGE_GROUPS] ([age_groupID], [age_group_code], [age_group_name]) VALUES (2, N'child', N'Çocuk')
INSERT [dbo].[AGE_GROUPS] ([age_groupID], [age_group_code], [age_group_name]) VALUES (3, N'baby', N'Bebek')
INSERT [dbo].[AGE_GROUPS] ([age_groupID], [age_group_code], [age_group_name]) VALUES (4, N'elderly', N'Yaşlı')
SET IDENTITY_INSERT [dbo].[AGE_GROUPS] OFF
GO
SET IDENTITY_INSERT [dbo].[FAMILY_STATUSES] ON
INSERT [dbo].[FAMILY_STATUSES] ([statusID], [status_code], [status_name]) VALUES (1, N'unknown', N'Durum bilinmiyor')
INSERT [dbo].[FAMILY_STATUSES] ([statusID], [status_code], [status_name]) VALUES (2, N'safe', N'Güvende')
INSERT [dbo].[FAMILY_STATUSES] ([statusID], [status_code], [status_name]) VALUES (3, N'noPhone', N'Telefonu yanında değil')
INSERT [dbo].[FAMILY_STATUSES] ([statusID], [status_code], [status_name]) VALUES (4, N'needsHelp', N'Yardım gerekiyor')
SET IDENTITY_INSERT [dbo].[FAMILY_STATUSES] OFF
GO
SET IDENTITY_INSERT [dbo].[FAMILY_PLANS] ON
INSERT [dbo].[FAMILY_PLANS] ([planID], [plan_code], [plan_name]) VALUES (1, N'none', N'Henüz karar yok')
INSERT [dbo].[FAMILY_PLANS] ([planID], [plan_code], [plan_name]) VALUES (2, N'stayHome', N'Evde kalıyor')
INSERT [dbo].[FAMILY_PLANS] ([planID], [plan_code], [plan_name]) VALUES (3, N'goToGathering', N'Toplanma alanına gidiyor')
INSERT [dbo].[FAMILY_PLANS] ([planID], [plan_code], [plan_name]) VALUES (4, N'goToRelative', N'Akrabaya gidiyor')
INSERT [dbo].[FAMILY_PLANS] ([planID], [plan_code], [plan_name]) VALUES (5, N'needsPickup', N'Alınması gerekiyor')
SET IDENTITY_INSERT [dbo].[FAMILY_PLANS] OFF
GO
SET IDENTITY_INSERT [dbo].[ILLNESSES] ON
INSERT [dbo].[ILLNESSES] ([illnessID], [illnes_desc]) VALUES (1, N'Diyabet')
INSERT [dbo].[ILLNESSES] ([illnessID], [illnes_desc]) VALUES (2, N'Kalp hastalığı')
INSERT [dbo].[ILLNESSES] ([illnessID], [illnes_desc]) VALUES (3, N'Yüksek tansiyon')
INSERT [dbo].[ILLNESSES] ([illnessID], [illnes_desc]) VALUES (4, N'Astım / KOAH')
INSERT [dbo].[ILLNESSES] ([illnessID], [illnes_desc]) VALUES (5, N'Epilepsi')
INSERT [dbo].[ILLNESSES] ([illnessID], [illnes_desc]) VALUES (6, N'Böbrek hastalığı (diyaliz)')
INSERT [dbo].[ILLNESSES] ([illnessID], [illnes_desc]) VALUES (7, N'Ciddi alerji')
INSERT [dbo].[ILLNESSES] ([illnessID], [illnes_desc]) VALUES (8, N'Hareket kısıtlılığı')
INSERT [dbo].[ILLNESSES] ([illnessID], [illnes_desc]) VALUES (9, N'Görme engeli')
INSERT [dbo].[ILLNESSES] ([illnessID], [illnes_desc]) VALUES (10, N'İşitme engeli')
INSERT [dbo].[ILLNESSES] ([illnessID], [illnes_desc]) VALUES (11, N'Hamilelik')
SET IDENTITY_INSERT [dbo].[ILLNESSES] OFF
GO
SET IDENTITY_INSERT [dbo].[REC_ADDRESS_TYPES] ON
INSERT [dbo].[REC_ADDRESS_TYPES] ([rec_address_typeID], [rec_address_type_name]) VALUES (1, N'ev')
INSERT [dbo].[REC_ADDRESS_TYPES] ([rec_address_typeID], [rec_address_type_name]) VALUES (2, N'iş')
INSERT [dbo].[REC_ADDRESS_TYPES] ([rec_address_typeID], [rec_address_type_name]) VALUES (3, N'okul')
SET IDENTITY_INSERT [dbo].[REC_ADDRESS_TYPES] OFF
GO
SET IDENTITY_INSERT [dbo].[USER_SKILLS] ON
INSERT [dbo].[USER_SKILLS] ([skillID], [skill_name], [skill_desc], [needs_cert]) VALUES (1, N'Ehliyetli Sürücü', N'Sürücü', 0)
INSERT [dbo].[USER_SKILLS] ([skillID], [skill_name], [skill_desc], [needs_cert]) VALUES (2, N'Tercüman', N'Tercüman / işaret dili', 0)
INSERT [dbo].[USER_SKILLS] ([skillID], [skill_name], [skill_desc], [needs_cert]) VALUES (3, N'Sağlık Çalışanı', N'Sağlık Çalışanı', 1)
INSERT [dbo].[USER_SKILLS] ([skillID], [skill_name], [skill_desc], [needs_cert]) VALUES (4, N'Arama Kurtarma', N'Arama Kurtarma', 1)
INSERT [dbo].[USER_SKILLS] ([skillID], [skill_name], [skill_desc], [needs_cert]) VALUES (5, N'KPR', N'Kalp Masajı', 1)
INSERT [dbo].[USER_SKILLS] ([skillID], [skill_name], [skill_desc], [needs_cert]) VALUES (6, N'İlk Yardım', N'İlk Yardım', 1)
INSERT [dbo].[USER_SKILLS] ([skillID], [skill_name], [skill_desc], [needs_cert]) VALUES (7, N'Psikolojik Destek', N'Psikolojik ilk yardım', 0)
INSERT [dbo].[USER_SKILLS] ([skillID], [skill_name], [skill_desc], [needs_cert]) VALUES (8, N'Elektrik / Gaz Ustası', N'Elektrik ve gaz tesisatı', 0)
SET IDENTITY_INSERT [dbo].[USER_SKILLS] OFF
GO
SET IDENTITY_INSERT [dbo].[EQUIPMENT] ON
INSERT [dbo].[EQUIPMENT] ([equipmentID], [equipment_name]) VALUES (1, N'İlk yardım çantası')
INSERT [dbo].[EQUIPMENT] ([equipmentID], [equipment_name]) VALUES (2, N'El feneri')
INSERT [dbo].[EQUIPMENT] ([equipmentID], [equipment_name]) VALUES (3, N'Araç')
INSERT [dbo].[EQUIPMENT] ([equipmentID], [equipment_name]) VALUES (4, N'Kriko / levye')
INSERT [dbo].[EQUIPMENT] ([equipmentID], [equipment_name]) VALUES (5, N'Jeneratör')
INSERT [dbo].[EQUIPMENT] ([equipmentID], [equipment_name]) VALUES (6, N'Battaniye')
SET IDENTITY_INSERT [dbo].[EQUIPMENT] OFF
GO
SET IDENTITY_INSERT [dbo].[HAZARD_TYPES] ON
INSERT [dbo].[HAZARD_TYPES] ([hazard_typeID], [hazard_code], [hazard_name]) VALUES (1, N'roadCollapse', N'Yol çöktü')
INSERT [dbo].[HAZARD_TYPES] ([hazard_typeID], [hazard_code], [hazard_name]) VALUES (2, N'gasLeak', N'Gaz kaçağı')
INSERT [dbo].[HAZARD_TYPES] ([hazard_typeID], [hazard_code], [hazard_name]) VALUES (3, N'powerLine', N'Kopan elektrik teli')
INSERT [dbo].[HAZARD_TYPES] ([hazard_typeID], [hazard_code], [hazard_name]) VALUES (4, N'damagedBuilding', N'Hasarlı bina')
INSERT [dbo].[HAZARD_TYPES] ([hazard_typeID], [hazard_code], [hazard_name]) VALUES (5, N'flooding', N'Su birikintisi')
INSERT [dbo].[HAZARD_TYPES] ([hazard_typeID], [hazard_code], [hazard_name]) VALUES (6, N'fire', N'Yangın')
SET IDENTITY_INSERT [dbo].[HAZARD_TYPES] OFF
GO
SET IDENTITY_INSERT [dbo].[NEED_STATUSES] ON
INSERT [dbo].[NEED_STATUSES] ([need_statusID], [status_code], [status_name]) VALUES (1, N'received', N'Talep alındı')
INSERT [dbo].[NEED_STATUSES] ([need_statusID], [status_code], [status_name]) VALUES (2, N'onTheWay', N'Yola çıktı')
INSERT [dbo].[NEED_STATUSES] ([need_statusID], [status_code], [status_name]) VALUES (3, N'delivered', N'Teslim edildi')
INSERT [dbo].[NEED_STATUSES] ([need_statusID], [status_code], [status_name]) VALUES (4, N'resolved', N'İhtiyaç giderildi')
SET IDENTITY_INSERT [dbo].[NEED_STATUSES] OFF
GO
SET IDENTITY_INSERT [dbo].[REPORT_TYPES] ON
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (1, 1, N'safe', N'Binadan çıktım', N'Güvendeyim', 0, 1)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (2, 1, N'trapped', N'Sıkıştım', N'Enkaz altındayım', 1, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (3, 1, N'collapsed', N'Bina yıkıldı', N'Bulunduğum bina', 1, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (4, 1, N'injured', N'Yaralıyım', N'Tıbbi yardım lazım', 1, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (5, 1, N'someone_trapped', N'Biri enkaz altında', N'Yakınımda ses var', 1, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (6, 1, N'gas_fire', N'Gaz kaçağı ya da yangın', N'Çevremde', 0, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (7, 2, N'safe', N'Güvendeyim', N'Yüksek bir yerdeyim', 0, 1)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (8, 2, N'water_trapped', N'Suyla mahsur kaldım', N'Çıkamıyorum', 1, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (9, 2, N'car_trapped', N'Araçta mahsurum', N'Su yükseliyor', 1, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (10, 2, N'injured', N'Yaralıyım', N'Tıbbi yardım lazım', 1, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (11, 2, N'rising', N'Su yükseliyor', N'Bulunduğum sokakta', 0, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (12, 3, N'safe', N'Güvendeyim', N'Yangından uzaktayım', 0, 1)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (13, 3, N'fire_trapped', N'Yangının içinde kaldım', N'Çıkış yok', 1, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (14, 3, N'smoke', N'Dumandan etkilendim', N'Nefes almakta zorlanıyorum', 1, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (15, 3, N'injured', N'Yaralıyım', N'Tıbbi yardım lazım', 1, 0)
INSERT [dbo].[REPORT_TYPES] ([report_typeID], [disasterID], [report_code], [report_title], [report_subtitle], [is_urgent], [is_safe]) VALUES (16, 3, N'approaching', N'Yangın yaklaşıyor', N'Evime ya da sokağıma', 0, 0)
SET IDENTITY_INSERT [dbo].[REPORT_TYPES] OFF
GO
SET IDENTITY_INSERT [dbo].[HELP_CALLS] ON
INSERT [dbo].[HELP_CALLS] ([callID], [title], [call_desc], [skillID], [latitude], [longitude], [call_status]) VALUES (1, N'Bilinç kaybı', N'Yaşlı bir kişi yere düştü, cevap vermiyor (örnek)', 5, 40.7591, 30.3631, N'open')
INSERT [dbo].[HELP_CALLS] ([callID], [title], [call_desc], [skillID], [latitude], [longitude], [call_status]) VALUES (2, N'Kanayan yaralı', N'Kolunda derin bir kesik var (örnek)', 6, 40.7612, 30.3668, N'open')
INSERT [dbo].[HELP_CALLS] ([callID], [title], [call_desc], [skillID], [latitude], [longitude], [call_status]) VALUES (3, N'Enkaz altında ses', N'Az hasarlı binanın girişinde (örnek)', 4, 40.7695, 30.3702, N'open')
INSERT [dbo].[HELP_CALLS] ([callID], [title], [call_desc], [skillID], [latitude], [longitude], [call_status]) VALUES (4, N'Panik atak', N'Toplanma alanında genç bir kadın (örnek)', 7, 40.7768, 30.379, N'open')
SET IDENTITY_INSERT [dbo].[HELP_CALLS] OFF
GO

