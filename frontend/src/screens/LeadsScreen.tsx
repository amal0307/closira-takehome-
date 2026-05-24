import { useMemo, useState } from "react";
import { ScrollView, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { useNavigation } from "@react-navigation/native";
import type { NativeStackNavigationProp } from "@react-navigation/native-stack";

import { ScreenHeader } from "../components/ScreenHeader";
import { LeadCard } from "../components/LeadCard";
import { FilterChip } from "../components/FilterChip";
import { EmptyState } from "../components/EmptyState";
import { getEnquiries } from "../utils/data";
import type { RootStackParamList } from "../navigation/types";
import type { Status } from "../types/api";

type Filter = "all" | "new" | "qualified" | "escalated";

const FILTERS: { key: Filter; label: string }[] = [
    { key: "all", label: "All" },
    { key: "new", label: "New" },
    { key: "qualified", label: "Qualified" },
    { key: "escalated", label: "Escalated" },
];

export function LeadsScreen() {
    const navigation =
        useNavigation<NativeStackNavigationProp<RootStackParamList>>();
    const [filter, setFilter] = useState<Filter>("all");
    const enquiries = getEnquiries();

    const counts = useMemo(() => {
        const c = { all: enquiries.length, new: 0, qualified: 0, escalated: 0 };
        for (const e of enquiries) {
            if (e.status === "new") c.new++;
            else if (e.status === "qualified") c.qualified++;
            else if (e.status === "escalated") c.escalated++;
        }
        return c;
    }, [enquiries]);

    const visible = useMemo(() => {
        if (filter === "all") return enquiries;
        return enquiries.filter((e) => e.status === (filter as Status));
    }, [filter, enquiries]);

    return (
        <SafeAreaView className="flex-1 bg-ink-50" edges={["top"]}>
            <ScreenHeader title="Leads" subtitle="All inbound enquiries" />

            <View className="px-5 pb-3">
                <ScrollView
                    horizontal
                    showsHorizontalScrollIndicator={false}
                    contentContainerStyle={{ gap: 8 }}
                >
                    {FILTERS.map((f) => (
                        <FilterChip
                            key={f.key}
                            label={f.label}
                            active={filter === f.key}
                            onPress={() => setFilter(f.key)}
                            count={counts[f.key]}
                        />
                    ))}
                </ScrollView>
            </View>

            <ScrollView
                className="flex-1 px-5"
                showsVerticalScrollIndicator={false}
                contentContainerStyle={{ paddingBottom: 24 }}
            >
                {visible.length === 0 ? (
                    <EmptyState
                        title="No leads in this view"
                        description="Try a different filter or check back when new enquiries arrive."
                    />
                ) : (
                    visible.map((enquiry) => (
                        <LeadCard
                            key={enquiry.id}
                            enquiry={enquiry}
                            onPress={() =>
                                navigation.navigate("ConversationDetail", {
                                    enquiryId: enquiry.id,
                                })
                            }
                        />
                    ))
                )}
            </ScrollView>
        </SafeAreaView>
    );
}